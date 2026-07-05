import cognee
from cognee import SearchType
from app.models.graph import (
    NodeType, RelationshipType,
    AgentEvent, GraphExplorerQuery,
)
from app.core.analytics import analytics
import structlog
import json
from datetime import datetime
from typing import Optional

logger = structlog.get_logger(__name__)


class GraphService:
    async def store_event(self, event: AgentEvent) -> str:
        event_text = self._event_to_text(event)
        metadata = {
            "agent_id": event.agent_id,
            "agent_name": event.agent_name or event.agent_id,
            "agent_type": event.agent_type or "unknown",
            "framework": event.framework or "unknown",
            "event_type": event.event_type,
            "trace_id": event.trace_id,
            "parent_event_id": event.parent_event_id or "",
            "event_id": event.event_id,
            "timestamp": event.timestamp.isoformat(),
        }
        metadata.update(event.metadata)

        try:
            await cognee.remember(
                event_text,
                dataset_name=f"agent_{event.agent_id}",
                user_id=event.agent_id,
                metadata=metadata,
            )
            logger.info(
                "stored event in cognee graph",
                agent_id=event.agent_id,
                event_type=event.event_type,
                event_id=event.event_id,
            )
        except Exception as e:
            logger.warning("cognee remember failed", error=str(e))

        analytics.insert_event(
            event_id=event.event_id,
            agent_id=event.agent_id,
            event_type=event.event_type,
            event_data=json.dumps(event.event_data),
            timestamp=event.timestamp.isoformat(),
            trace_id=event.trace_id,
            parent_event_id=event.parent_event_id,
        )

        return event.event_id

    def _event_to_text(self, event: AgentEvent) -> str:
        base = f"[{event.event_type.upper()}] Agent {event.agent_name or event.agent_id}"
        event_data = event.event_data

        if event.event_type == "prompt":
            return f"{base} received prompt: {event_data.get('prompt', str(event_data)[:500])}"
        elif event.event_type == "memory_retrieval":
            return f"{base} retrieved memory {event_data.get('memory_id', '')}: {event_data.get('content', str(event_data)[:300])}"
        elif event.event_type == "memory_storage":
            return f"{base} stored memory {event_data.get('memory_id', '')}: {event_data.get('content', str(event_data)[:300])}"
        elif event.event_type == "tool_call":
            tool = event_data.get("tool_name", "unknown")
            inp = event_data.get("input", {})
            out = event_data.get("output", {})
            return f"{base} called tool {tool} with input {json.dumps(inp)[:200]} and got output {json.dumps(out)[:200]}"
        elif event.event_type == "decision":
            decision = event_data.get("decision", str(event_data)[:300])
            reasoning = event_data.get("reasoning", "")
            return f"{base} made decision: {decision}. Reasoning: {reasoning}"
        elif event.event_type == "output":
            return f"{base} generated output: {event_data.get('output', str(event_data)[:500])}"
        elif event.event_type == "error":
            return f"{base} encountered error: {event_data.get('error', str(event_data)[:500])}"
        else:
            return f"{base} {event.event_type}: {json.dumps(event_data)[:500]}"

    async def get_agent_trace(
        self, agent_id: str, limit: int = 100
    ) -> list[dict]:
        try:
            results = await cognee.recall(
                f"Show me all events for agent {agent_id}",
                datasets=[f"agent_{agent_id}"],
                top_k=limit,
            )
            return [
                {
                    "event_id": getattr(r, "metadata", {}).get("event_id", ""),
                    "event_type": getattr(r, "metadata", {}).get("event_type", "unknown"),
                    "event_data": r.text if hasattr(r, "text") else str(r),
                    "timestamp": str(getattr(r, "metadata", {}).get("timestamp", "")),
                    "trace_id": getattr(r, "metadata", {}).get("trace_id", ""),
                }
                for r in results
            ]
        except Exception as e:
            logger.warning("cognee recall for trace failed, falling back to sqlite", error=str(e))
            return analytics.query_events(agent_id=agent_id, limit=limit)

    async def query_graph(
        self, query: GraphExplorerQuery
    ) -> tuple[list[dict], list[dict]]:
        try:
            results = await cognee.recall(
                f"List all available data about agents and events",
                query_type=SearchType.GRAPH_COMPLETION,
                top_k=query.limit,
            )
            nodes = [
                {
                    "id": getattr(r, "metadata", {}).get("event_id", ""),
                    "type": getattr(r, "metadata", {}).get("event_type", "Memory"),
                    "data": r.text[:200] if hasattr(r, "text") else str(r)[:200],
                    "timestamp": str(getattr(r, "metadata", {}).get("timestamp", "")),
                }
                for r in results
            ]
            return nodes, []
        except Exception as e:
            logger.warning("cognee graph query failed, falling back to sqlite", error=str(e))
            rows = analytics.query_events(
                agent_id=query.agent_id,
                event_type=query.node_type.value if query.node_type else None,
                limit=query.limit,
                offset=query.offset,
                time_range_hours=query.time_range_hours,
            )
            return [
                {
                    "id": r.get("event_id", ""),
                    "type": r.get("event_type", "Memory"),
                    "data": r.get("event_data", "")[:200],
                    "timestamp": r.get("timestamp", ""),
                }
                for r in rows
            ], []

    async def build_causality_chain(
        self, event_id: str, max_depth: int = 10
    ) -> list[dict]:
        try:
            results = await cognee.recall(
                f"Show the chain of events leading to and from event {event_id}",
                query_type=SearchType.GRAPH_COMPLETION_COT,
                top_k=max_depth,
            )
            return [
                {
                    "text": r.text if hasattr(r, "text") else str(r),
                    "metadata": getattr(r, "metadata", {}),
                }
                for r in results
            ]
        except Exception as e:
            logger.warning("cognee causality chain failed", error=str(e))
            rows = analytics.query_events(limit=max_depth)
            return [
                {"text": r.get("event_data", ""), "metadata": r}
                for r in rows
            ]

    async def get_agent_summary(self, agent_id: str) -> dict:
        try:
            results = await cognee.recall(
                f"Summarize everything about agent {agent_id}",
                datasets=[f"agent_{agent_id}"],
                query_type=SearchType.SUMMARIES,
                top_k=5,
            )
            summary_text = "\n".join(
                r.text if hasattr(r, "text") else str(r) for r in results
            )
        except Exception as e:
            logger.warning("cognee summary failed", error=str(e))
            summary_text = ""

        events = analytics.query_events(agent_id=agent_id, limit=20)
        event_counts = analytics.get_event_counts_by_type(agent_id=agent_id)

        return {
            "agent_id": agent_id,
            "cognee_summary": summary_text[:500] if summary_text else None,
            "recent_events": len(events),
            "event_type_breakdown": event_counts,
        }

    async def get_downstream_impact(
        self, node_id: str, max_depth: int = 5
    ) -> list[dict]:
        try:
            results = await cognee.recall(
                f"What is the downstream impact and effects of {node_id}",
                query_type=SearchType.GRAPH_COMPLETION_DECOMPOSITION,
                top_k=max_depth,
            )
            return [
                {
                    "text": r.text if hasattr(r, "text") else str(r),
                    "metadata": getattr(r, "metadata", {}),
                }
                for r in results
            ]
        except Exception as e:
            logger.warning("cognee impact analysis failed", error=str(e))
            return []


graph_service = GraphService()
