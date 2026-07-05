from app.core.analytics import analytics
from app.models.security_advanced import (
    SecurityEvent, AttackPropagation, MemoryPoisoningReport,
    SecurityDashboard, AttackType, AttackSeverity,
)
import structlog
import json
from datetime import datetime, timedelta
from collections import defaultdict

logger = structlog.get_logger(__name__)


class AdvancedSecurityService:
    async def report_security_event(self, event: SecurityEvent) -> dict:
        analytics.db_insert_security_event(
            event_id=event.event_id,
            attack_type=event.attack_type.value,
            severity=event.severity.value,
            title=event.title,
            description=event.description,
            source_agent_id=event.source_agent_id,
            target_agent_ids=json.dumps(event.target_agent_ids),
            affected_memory_ids=json.dumps(event.affected_memory_ids),
            affected_tool_names=json.dumps(event.affected_tool_names),
            indicators=json.dumps(event.indicators),
            raw_evidence=json.dumps(event.raw_evidence),
            risk_score=event.risk_score,
        )
        logger.warning(
            "security event reported",
            attack_type=event.attack_type.value,
            severity=event.severity.value,
            title=event.title,
        )
        return {"event_id": event.event_id, "status": "reported"}

    async def get_dashboard(self) -> SecurityDashboard:
        events = analytics.db_get_security_events(limit=100)
        critical = [e for e in events if e.get("severity") in ("critical", "high")]
        active = [e for e in events if not e.get("mitigated")]
        attack_types = defaultdict(int)
        for e in events:
            attack_types[e.get("attack_type", "unknown")] += 1

        agents_at_risk = set()
        for e in events:
            if e.get("source_agent_id"):
                agents_at_risk.add(e["source_agent_id"])
            targets = e.get("target_agent_ids", [])
            if isinstance(targets, str):
                try:
                    targets = json.loads(targets)
                except Exception:
                    targets = []
            agents_at_risk.update(targets)

        return SecurityDashboard(
            total_alerts=len(events),
            critical_alerts=len(critical),
            active_attacks=len(active),
            mitigated_attacks=len(events) - len(active),
            top_attack_types=dict(sorted(attack_types.items(), key=lambda x: -x[1])[:5]),
            agents_at_risk=list(agents_at_risk),
            recent_events=[SecurityEvent(**e) for e in events[:10] if self._validate_event(e)],
            risk_trend=self._build_risk_trend(events),
        )

    async def get_attack_propagation(self, event_id: str) -> AttackPropagation:
        events = analytics.db_get_security_events(event_id=event_id)
        all_events = analytics.db_get_security_events(limit=100)

        if not events:
            return AttackPropagation(source={}, propagation_chain=[])

        target_event = events[0]
        target_ids = target_event.get("target_agent_ids", [])
        if isinstance(target_ids, str):
            try:
                target_ids = json.loads(target_ids)
            except Exception:
                target_ids = []

        memory_ids = target_event.get("affected_memory_ids", [])
        if isinstance(memory_ids, str):
            try:
                memory_ids = json.loads(memory_ids)
            except Exception:
                memory_ids = []

        related = [
            e for e in all_events
            if e.get("source_agent_id") in target_ids
               or e.get("event_id") == event_id
        ]

        return AttackPropagation(
            source=target_event,
            propagation_chain=[{
                "event_id": e.get("event_id"),
                "attack_type": e.get("attack_type"),
                "severity": e.get("severity"),
                "title": e.get("title"),
                "detected_at": str(e.get("detected_at", "")),
            } for e in related],
            total_agents_affected=len(target_ids),
            total_memories_affected=len(memory_ids),
            containment_status="contained" if target_event.get("mitigated") else "active",
        )

    async def analyze_memory_poisoning(self, memory_id: str) -> MemoryPoisoningReport:
        events = analytics.db_get_security_events(attack_type="memory_poisoning", limit=50)
        events += analytics.db_get_security_events(attack_type="prompt_injection", limit=50)

        matching = [e for e in events if memory_id in str(e.get("affected_memory_ids", []))]
        agents = set()
        for e in matching:
            if e.get("source_agent_id"):
                agents.add(e["source_agent_id"])

        return MemoryPoisoningReport(
            memory_id=memory_id,
            content_preview=f"Memory {memory_id[:12]}...",
            inserted_by=list(agents)[0] if agents else None,
            inserted_at=datetime.utcnow(),
            agents_that_retrieved=list(agents),
            decisions_influenced=len(matching),
            risk_score=min(1.0, len(matching) * 0.1),
            propagation_depth=len(matching),
            recommended_action="Review and validate memory content. Consider quarantining affected agents."
            if matching
            else "No immediate action required.",
        )

    async def get_agent_threat_profile(self, agent_id: str) -> dict:
        events = analytics.db_get_security_events(limit=100)
        agent_events = [
            e for e in events
            if e.get("source_agent_id") == agent_id
               or agent_id in str(e.get("target_agent_ids", []))
        ]
        return {
            "agent_id": agent_id,
            "total_events_involved": len(agent_events),
            "as_source": sum(1 for e in agent_events if e.get("source_agent_id") == agent_id),
            "as_target": sum(1 for e in agent_events if agent_id in str(e.get("target_agent_ids", []))),
            "attack_types": list(set(e.get("attack_type", "") for e in agent_events)),
            "risk_score": min(1.0, len(agent_events) * 0.15),
        }

    async def mitigate_event(self, event_id: str, action: str) -> dict:
        analytics.db_mitigate_security_event(event_id, action)
        return {"event_id": event_id, "status": "mitigated", "action": action}

    def _validate_event(self, e: dict) -> bool:
        return bool(e.get("event_id"))

    def _build_risk_trend(self, events: list[dict]) -> list[dict]:
        daily = defaultdict(int)
        for e in events:
            ts = e.get("detected_at") or e.get("timestamp", "")
            day = ts[:10] if isinstance(ts, str) else "unknown"
            daily[day] += 1
        return [{"date": d, "count": c} for d, c in sorted(daily.items())[-30:]]


advanced_security = AdvancedSecurityService()
