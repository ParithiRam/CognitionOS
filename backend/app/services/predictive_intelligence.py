from app.core.analytics import analytics
from app.models.predictions import (
    Prediction, AgentRiskAssessment, MemoryDecayPrediction,
    ServiceOutagePrediction, PredictionsResponse, RiskCategory,
)
from app.services.memory_observatory import memory_observatory
from app.models.memory import MemoryObservatoryQuery
import structlog
import json
from datetime import datetime, timedelta
from collections import defaultdict

logger = structlog.get_logger(__name__)


class PredictiveIntelligenceService:
    async def generate_predictions(self) -> PredictionsResponse:
        predictions = []
        agent_risks = await self._assess_agent_risks()
        memory_decays = await self._predict_memory_decay()
        service_outages = await self._predict_service_outages()

        if agent_risks:
            worst = max(agent_risks, key=lambda a: a.failure_probability)
            predictions.append(Prediction(
                category=RiskCategory.AGENT_FAILURE,
                title=f"Agent {worst.agent_id} has elevated failure risk",
                description=f"Failure probability: {worst.failure_probability:.0%}. Error trend: {worst.error_rate_trend}",
                probability=worst.failure_probability,
                risk_score=worst.failure_probability * 0.8,
                related_entities=[worst.agent_id],
                signals=["Elevated error rate", "Memory staleness", "Tool reliability concerns"],
                recommended_action="Review agent configuration and memory freshness",
            ))

        if memory_decays:
            stale = [m for m in memory_decays if m.days_to_stale < 7]
            for m in stale[:3]:
                predictions.append(Prediction(
                    category=RiskCategory.MEMORY_DECAY,
                    title="Memory decay risk detected",
                    description=f"Memory {m.memory_id[:8]} will go stale in {m.days_to_stale:.0f} days",
                    probability=min(1.0, 30 / max(m.days_to_stale, 1)),
                    risk_score=0.5,
                    related_entities=[m.memory_id],
                    signals=["Low freshness score", "Infrequent access pattern"],
                    recommended_action=m.recommended_action,
                ))

        return PredictionsResponse(
            predictions=predictions,
            agent_risks=agent_risks,
            memory_decays=memory_decays,
            service_outages=service_outages,
            top_risk=predictions[0] if predictions else None,
        )

    async def assess_agent_risk(self, agent_id: str) -> AgentRiskAssessment:
        events = analytics.query_events(agent_id=agent_id, limit=100)
        errors = [e for e in events if e.get("event_type") == "error"]
        tool_calls = [e for e in events if e.get("event_type") == "tool_call"]

        failure_prob = min(1.0, len(errors) / max(len(events), 1))
        error_trend = "increasing" if len(errors) > 10 else "stable" if len(errors) > 3 else "low"

        return AgentRiskAssessment(
            agent_id=agent_id,
            failure_probability=failure_prob,
            error_rate_trend=error_trend,
            performance_score=max(0, 1.0 - failure_prob),
            security_risk=0.1 if errors else 0.0,
            memory_staleness_risk=0.3 if not tool_calls else 0.1,
            tool_reliability_risk=0.2 if tool_calls and len(errors) > len(tool_calls) * 0.1 else 0.0,
            recommendations=self._generate_recommendations(agent_id, failure_prob, error_trend),
        )

    async def predict_memory_decay(self, memory_id: str = "") -> MemoryDecayPrediction:
        report = await memory_observatory.get_health_report()
        if memory_id:
            memories = [m for m in report.recently_added if m.memory_id == memory_id]
        else:
            memories = report.recently_added[:1]

        if not memories:
            return MemoryDecayPrediction(memory_id=memory_id or "unknown")

        m = memories[0]
        decay_rate = max(0.01, (1.0 - m.freshness_score) / max((datetime.utcnow() - m.created_at).days, 1))
        days_to_stale = m.freshness_score / max(decay_rate, 0.01)

        return MemoryDecayPrediction(
            memory_id=m.memory_id,
            content_preview=m.content_preview,
            current_freshness=m.freshness_score,
            estimated_decay_rate=decay_rate,
            days_to_stale=days_to_stale,
            criticality="high" if days_to_stale < 7 else "medium" if days_to_stale < 30 else "low",
            recommended_action=f"Re-validate memory within {int(days_to_stale)} days to maintain freshness",
        )

    async def _assess_agent_risks(self) -> list[AgentRiskAssessment]:
        top_agents = analytics.get_top_agents(limit=10)
        risks = []
        for a in top_agents:
            risk = await self.assess_agent_risk(a["agent_id"])
            risks.append(risk)
        return risks

    async def _predict_memory_decay(self) -> list[MemoryDecayPrediction]:
        all_memories = await memory_observatory.query_observatory(MemoryObservatoryQuery(limit=200))
        decays = []
        for m in all_memories.stale_memories[:5]:
            decays.append(MemoryDecayPrediction(
                memory_id=m.memory_id,
                content_preview=m.content_preview,
                current_freshness=m.freshness_score,
                estimated_decay_rate=0.05,
                days_to_stale=0,
                criticality="high",
                recommended_action="Memory is stale. Re-validate or remove.",
            ))
        return decays

    async def _predict_service_outages(self) -> list[ServiceOutagePrediction]:
        incidents = analytics.db_get_incidents(limit=20)
        services = defaultdict(list)
        for inc in incidents:
            services[inc.get("service", "unknown")].append(inc)

        outages = []
        for svc, incs in services.items():
            recent = sum(1 for i in incs if self._is_recent(i, 7))
            outage = ServiceOutagePrediction(
                service_name=svc,
                failure_probability=min(1.0, recent * 0.1),
                leading_indicators=[f"{recent} incidents in last 7 days"],
                error_rate_trend="increasing" if recent > 3 else "stable",
                deployment_risk=0.3 if recent > 2 else 0.1,
            )
            outages.append(outage)
        return outages

    def _is_recent(self, incident: dict, days: int) -> bool:
        ts = incident.get("detected_at") or incident.get("timestamp")
        if ts:
            try:
                dt = datetime.fromisoformat(ts) if isinstance(ts, str) else ts
                return (datetime.utcnow() - dt).days <= days
            except Exception:
                pass
        return True

    def _generate_recommendations(self, agent_id: str, failure_prob: float, trend: str) -> list[str]:
        recs = []
        if failure_prob > 0.2:
            recs.append("Review recent errors and adjust agent instructions")
        if trend == "increasing":
            recs.append("Error rate is increasing. Consider pausing agent for review")
        recs.append("Ensure memories are fresh and relevant")
        return recs


predictive_intelligence = PredictiveIntelligenceService()
