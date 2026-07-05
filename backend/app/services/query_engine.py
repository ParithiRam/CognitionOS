import cognee
from cognee import SearchType
from app.models.graph import QueryRequest, QueryResponse
from app.services.graph_service import graph_service
from app.core.cache import cache
import structlog
import json
import time

logger = structlog.get_logger(__name__)


class QueryEngine:
    async def query(self, request: QueryRequest) -> QueryResponse:
        start = time.time()
        cache_key = f"query:{hash(request.query)}:{request.agent_id}"
        cached = await cache.get(cache_key)
        if cached:
            data = json.loads(cached)
            return QueryResponse(**data)

        graph_context = await self._retrieve_graph_context(request)
        answer = await self._answer_with_cognee(request, graph_context)

        nodes, edges = graph_context["nodes"], graph_context["edges"]
        response = QueryResponse(
            answer=answer,
            trace_path=graph_context["trace_path"],
            confidence=0.85,
            query_time_ms=(time.time() - start) * 1000,
            graph_nodes=nodes,
            graph_edges=edges,
        )

        await cache.setex(cache_key, 60, response.model_dump_json())
        return response

    async def _retrieve_graph_context(self, request: QueryRequest) -> dict:
        events = []
        nodes = []
        edges = []
        trace_path = []

        try:
            datasets = (
                [f"agent_{request.agent_id}"]
                if request.agent_id
                else None
            )

            results = await cognee.recall(
                request.query,
                datasets=datasets,
                query_type=SearchType.GRAPH_COMPLETION_DECOMPOSITION,
                top_k=20,
            )

            for r in results:
                text = r.text if hasattr(r, "text") else str(r)
                meta = r.metadata if hasattr(r, "metadata") else {}

                trace_path.append({
                    "event_type": meta.get("event_type", "memory"),
                    "data": text[:300],
                    "timestamp": str(meta.get("timestamp", "")),
                })
                nodes.append({
                    "id": meta.get("event_id", ""),
                    "type": meta.get("event_type", "Memory"),
                    "data": text[:200],
                })

        except Exception as e:
            logger.warning("cognee retrieve context failed", error=str(e))

        if not trace_path and request.agent_id:
            evts = await graph_service.get_agent_trace(request.agent_id, 20)
            events = evts
            for e in evts:
                trace_path.append({
                    "event_type": e.get("event_type", "unknown"),
                    "data": e.get("event_data", "")[:300],
                    "timestamp": str(e.get("timestamp", "")),
                })
            nodes = [e for e in evts]
            edges = []

        return {
            "trace_path": trace_path[:20],
            "nodes": nodes[:50],
            "edges": edges,
            "events": events[:100],
        }

    async def _answer_with_cognee(
        self, request: QueryRequest, context: dict
    ) -> str:
        try:
            datasets = (
                [f"agent_{request.agent_id}"]
                if request.agent_id
                else None
            )

            is_why = any(
                w in request.query.lower()
                for w in ["why", "what caused", "root cause", "reason"]
            )
            search_type = (
                SearchType.GRAPH_COMPLETION_COT
                if is_why
                else SearchType.GRAPH_COMPLETION
            )

            results = await cognee.recall(
                request.query,
                datasets=datasets,
                query_type=search_type,
                top_k=10,
                retriever_specific_config={
                    "include_global_context_index": True,
                    "global_context_index_top_k": 3,
                },
            )

            answer_parts = []
            for r in results:
                text = r.text if hasattr(r, "text") else str(r)
                score = r.score if hasattr(r, "score") else None
                source = r.source if hasattr(r, "source") else "graph"
                answer_parts.append(f"[{source}] {text}")

            if answer_parts:
                return "\n".join(answer_parts)

        except Exception as e:
            logger.warning("cognee answer failed", error=str(e))

        return self._fallback_answer(request.query, context)

    def _fallback_answer(self, query: str, context: dict) -> str:
        events = context.get("events", [])
        if not events:
            return (
                "No trace data found. Ensure agents are instrumented with the "
                "CognitionOS SDK and NVIDIA_API_KEY is set for AI-powered analysis."
            )

        summary = f"Found {len(events)} events. "
        error_events = [e for e in events if e.get("event_type") == "error"]
        tool_events = [e for e in events if e.get("event_type") == "tool_call"]

        if error_events:
            summary += f"Detected {len(error_events)} errors. "
        if tool_events:
            summary += f"Recorded {len(tool_events)} tool calls. "

        summary += (
            "Set NVIDIA_API_KEY and ensure cognee is properly initialized "
            "for full AI analysis."
        )
        return summary


query_engine = QueryEngine()
