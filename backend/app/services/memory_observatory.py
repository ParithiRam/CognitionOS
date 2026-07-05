import cognee
from cognee import SearchType
from app.core.analytics import analytics
from app.models.memory import (
    MemoryScore, MemoryInfluenceResponse, MemoryObservatoryQuery,
    MemoryObservatoryResponse, MemoryHealthReport,
)
import structlog
import json
from datetime import datetime, timedelta
from collections import defaultdict

logger = structlog.get_logger(__name__)


class MemoryObservatoryService:
    async def get_memory_influence(self, memory_id: str) -> MemoryInfluenceResponse:
        try:
            results = await cognee.recall(
                f"Trace the influence and usage of memory {memory_id}",
                query_type=SearchType.GRAPH_COMPLETION_COT,
                top_k=50,
            )
            agents = set()
            downstream = set()
            decisions = 0
            for r in results:
                meta = r.metadata if hasattr(r, "metadata") else {}
                if meta.get("event_type") == "decision":
                    decisions += 1
                agent = meta.get("agent_id", "")
                if agent:
                    agents.add(agent)

            return MemoryInfluenceResponse(
                memory_id=memory_id,
                direct_agents=list(agents),
                downstream_agents=list(downstream),
                total_decisions_influenced=decisions,
                risk_level="high" if decisions > 50 else "medium" if decisions > 10 else "low",
            )
        except Exception as e:
            logger.warning("memory influence query failed", error=str(e))
            return MemoryInfluenceResponse(memory_id=memory_id)

    async def query_observatory(self, query: MemoryObservatoryQuery) -> MemoryObservatoryResponse:
        memories = []
        try:
            results = await cognee.recall(
                "Show all stored memories with their metadata",
                query_type=SearchType.GRAPH_COMPLETION,
                top_k=query.limit + query.offset,
            )
            for r in results:
                meta = r.metadata if hasattr(r, "metadata") else {}
                if query.agent_id and meta.get("agent_id") != query.agent_id:
                    continue
                memories.append(self._score_from_result(r))
        except Exception as e:
            logger.warning("observatory query failed, using sqlite fallback", error=str(e))
            events = analytics.query_events(
                agent_id=query.agent_id,
                event_type="memory_storage",
                limit=query.limit + query.offset,
            )
            for e in events:
                memories.append(MemoryScore(
                    memory_id=e.get("event_id", ""),
                    content_preview=str(e.get("event_data", ""))[:100],
                    agent_ids=[e.get("agent_id", "")],
                ))

        memories.sort(key=lambda m: getattr(m, query.sort_by, 0), reverse=True)
        total = len(memories)
        page = memories[query.offset:query.offset + query.limit]

        return MemoryObservatoryResponse(
            memories=page,
            total=total,
            top_influencers=[m for m in memories[:5] if m.influence_score > query.min_influence],
            stale_memories=[m for m in memories if m.freshness_score < 0.3],
            high_risk_memories=[m for m in memories if m.risk_score > query.max_risk * 0.7],
        )

    async def get_health_report(self) -> MemoryHealthReport:
        all_memories = await self.query_observatory(MemoryObservatoryQuery(limit=200))
        return MemoryHealthReport(
            total_memories=all_memories.total,
            active_memories=sum(1 for m in all_memories.memories if m.freshness_score > 0.5),
            stale_memories=len(all_memories.stale_memories),
            high_risk_memories=len(all_memories.high_risk_memories),
            avg_influence_score=(
                sum(m.influence_score for m in all_memories.memories) / max(len(all_memories.memories), 1)
            ),
            avg_trust_score=(
                sum(m.trust_score for m in all_memories.memories) / max(len(all_memories.memories), 1)
            ),
            avg_freshness_score=(
                sum(m.freshness_score for m in all_memories.memories) / max(len(all_memories.memories), 1)
            ),
            memory_distribution_by_agent=self._compute_agent_distribution(all_memories.memories),
            top_most_influential=all_memories.top_influencers[:5],
            recently_added=sorted(all_memories.memories, key=lambda m: m.created_at, reverse=True)[:5],
        )

    async def analyze_memory_propagation(self, memory_id: str) -> dict:
        try:
            results = await cognee.recall(
                f"How did memory {memory_id} propagate through agents and influence decisions",
                query_type=SearchType.GRAPH_COMPLETION_DECOMPOSITION,
                top_k=30,
            )
            chain = []
            for r in results:
                chain.append({
                    "text": r.text if hasattr(r, "text") else str(r),
                    "metadata": r.metadata if hasattr(r, "metadata") else {},
                })
            return {"memory_id": memory_id, "propagation_chain": chain, "depth": len(chain)}
        except Exception as e:
            logger.warning("memory propagation analysis failed", error=str(e))
            return {"memory_id": memory_id, "propagation_chain": [], "depth": 0}

    def _score_from_result(self, r) -> MemoryScore:
        meta = r.metadata if hasattr(r, "metadata") else {}
        text = r.text if hasattr(r, "text") else ""
        agent_id = meta.get("agent_id", "")
        event_type = meta.get("event_type", "")
        timestamp_str = meta.get("timestamp", "")
        ts = datetime.fromisoformat(timestamp_str) if timestamp_str else datetime.utcnow()

        days_old = (datetime.utcnow() - ts).days
        freshness = max(0.0, 1.0 - days_old / 90)
        usage_count = 1
        influence = 0.5 if event_type == "memory_retrieval" else 0.1
        risk = 0.8 if event_type == "memory_storage" and len(text) > 500 else 0.1

        return MemoryScore(
            memory_id=meta.get("event_id", "") or meta.get("memory_id", ""),
            content_preview=text[:100] if text else "",
            agent_ids=[agent_id] if agent_id else [],
            influence_score=influence,
            usage_count=usage_count,
            freshness_score=freshness,
            risk_score=risk,
            trust_score=1.0 - risk,
            last_accessed=ts,
            created_at=ts,
        )

    def _compute_agent_distribution(self, memories: list[MemoryScore]) -> dict:
        dist = defaultdict(int)
        for m in memories:
            for a in m.agent_ids:
                dist[a] += 1
        return dict(dist)


memory_observatory = MemoryObservatoryService()
