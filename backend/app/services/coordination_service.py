from app.core.analytics import analytics
from app.services.graph_service import graph_service
from app.models.graph import GraphExplorerQuery
import structlog
import json
from collections import defaultdict

logger = structlog.get_logger(__name__)


class CoordinationService:
    async def get_agent_coordination_graph(self, depth: int = 3) -> dict:
        nodes, _ = await graph_service.query_graph(GraphExplorerQuery(limit=100))
        agent_ids = set(n.get("id", "") for n in nodes if n.get("type") in ("Agent", "tool_call", "decision"))

        agent_events = {}
        for aid in list(agent_ids)[:20]:
            events = analytics.query_events(agent_id=aid, limit=50)
            if events:
                agent_events[aid] = events

        dependencies = self._infer_dependencies(agent_events)
        bottlenecks = self._detect_bottlenecks(agent_events, dependencies)

        return {
            "agents": [
                {
                    "agent_id": aid,
                    "event_count": len(evts),
                    "event_types": list(set(e.get("event_type", "") for e in evts)),
                    "tools_used": list(set(
                        e.get("event_data", {}).get("tool_name", "")
                        if isinstance(e.get("event_data"), dict) else ""
                        for e in evts if e.get("event_type") == "tool_call"
                    )),
                }
                for aid, evts in agent_events.items()
            ],
            "dependencies": dependencies,
            "bottlenecks": bottlenecks,
            "total_agents": len(agent_events),
        }

    async def get_agent_dependencies(self, agent_id: str) -> dict:
        events = analytics.query_events(agent_id=agent_id, limit=100)
        related = []
        for e in events:
            trace_id = e.get("trace_id")
            if trace_id:
                same_trace = analytics.query_events(limit=50)
                for se in same_trace:
                    if se.get("trace_id") == trace_id and se.get("agent_id") != agent_id:
                        related.append({
                            "agent_id": se.get("agent_id"),
                            "event_type": se.get("event_type"),
                            "trace_id": trace_id,
                        })

        return {
            "agent_id": agent_id,
            "upstream_dependencies": list(set(
                r["agent_id"] for r in related if r["event_type"] in ("output", "decision")
            )),
            "downstream_dependents": list(set(
                r["agent_id"] for r in related if r["event_type"] in ("prompt", "memory_retrieval")
            )),
            "shared_traces": list(set(r["trace_id"] for r in related)),
        }

    async def detect_bottlenecks(self) -> list[dict]:
        top_agents = analytics.get_top_agents(limit=20)
        bottlenecks = []
        for a in top_agents:
            events = analytics.query_events(agent_id=a["agent_id"], limit=100)
            errors = [e for e in events if e.get("event_type") == "error"]
            tool_calls = [e for e in events if e.get("event_type") == "tool_call"]
            error_rate = len(errors) / max(len(events), 1)
            if error_rate > 0.2 or len(tool_calls) > 50:
                bottlenecks.append({
                    "agent_id": a["agent_id"],
                    "bottleneck_type": "high_error_rate" if error_rate > 0.2 else "excessive_tool_calls",
                    "error_rate": error_rate,
                    "tool_call_count": len(tool_calls),
                    "event_count": a.get("event_count", len(events)),
                    "recommendation": "Review agent instructions and tool configurations",
                })
        return bottlenecks

    async def get_workflow_timeline(self, trace_id: str) -> list[dict]:
        all_events = analytics.query_events(limit=200)
        trace_events = [e for e in all_events if e.get("trace_id") == trace_id]
        trace_events.sort(key=lambda e: e.get("timestamp", ""))
        return [
            {
                "event_id": e.get("event_id", ""),
                "agent_id": e.get("agent_id", ""),
                "event_type": e.get("event_type", ""),
                "timestamp": str(e.get("timestamp", "")),
                "summary": str(e.get("event_data", ""))[:100],
            }
            for e in trace_events
        ]

    def _infer_dependencies(self, agent_events: dict) -> list[dict]:
        trace_groups = defaultdict(list)
        for aid, events in agent_events.items():
            for e in events:
                tid = e.get("trace_id")
                if tid:
                    trace_groups[tid].append((aid, e))

        deps = []
        seen = set()
        for tid, entries in trace_groups.items():
            for i, (a1, e1) in enumerate(entries):
                for j, (a2, e2) in enumerate(entries):
                    if a1 != a2:
                        pair = tuple(sorted([a1, a2]))
                        if pair not in seen:
                            seen.add(pair)
                            deps.append({
                                "source": a1,
                                "target": a2,
                                "trace_id": tid,
                                "relationship": "collaborates_with",
                            })
        return deps

    def _detect_bottlenecks(self, agent_events: dict, deps: list[dict]) -> list[dict]:
        agent_refs = defaultdict(int)
        for d in deps:
            agent_refs[d["source"]] += 1
            agent_refs[d["target"]] += 1

        total = sum(agent_refs.values()) or 1
        return [
            {"agent_id": aid, "reference_count": count, "bottleneck_score": count / total}
            for aid, count in sorted(agent_refs.items(), key=lambda x: -x[1])[:5]
            if count > 1
        ]


coordination = CoordinationService()
