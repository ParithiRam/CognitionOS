from app.core.analytics import analytics
from app.models.events import SecurityAlert
from app.models.security_advanced import SecurityEvent, AttackType, AttackSeverity
from app.config import settings
from app.core.kafka import producer
import structlog
import json
from datetime import datetime

logger = structlog.get_logger(__name__)


class AlertsService:
    async def store_alert(self, alert: SecurityAlert) -> dict:
        analytics.insert_alert(alert.model_dump(mode="json"))
        logger.info("alert stored", alert_type=alert.alert_type, severity=alert.severity)
        return {"alert_id": alert.alert_id, "status": "stored"}

    async def get_alerts(self, alert_type: str = "", severity: str = "", limit: int = 50) -> list[dict]:
        return analytics.get_alerts(
            alert_type=alert_type or None,
            severity=severity or None,
            limit=limit,
        )

    async def promote_to_security_event(self, alert_id: str) -> dict:
        alerts = analytics.get_alerts(limit=100)
        target = next((a for a in alerts if a.get("alert_id") == alert_id), None)
        if not target:
            return {"error": "alert not found"}

        attack_type = self._map_alert_type(target.get("alert_type", ""))
        event = SecurityEvent(
            attack_type=attack_type,
            severity=self._map_severity(target.get("severity", "medium")),
            title=target.get("alert_type", "Security alert"),
            description=target.get("description", ""),
            source_agent_id=target.get("source_agent_id"),
            raw_evidence=target,
            risk_score=0.7 if target.get("severity") in ("critical", "high") else 0.3,
        )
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
        return {"alert_id": alert_id, "security_event_id": event.event_id, "status": "promoted"}

    async def get_alert_summary(self) -> dict:
        alerts = analytics.get_alerts(limit=200)
        by_type = {}
        by_severity = {}
        for a in alerts:
            t = a.get("alert_type", "unknown")
            s = a.get("severity", "unknown")
            by_type[t] = by_type.get(t, 0) + 1
            by_severity[s] = by_severity.get(s, 0) + 1
        return {
            "total": len(alerts),
            "by_type": by_type,
            "by_severity": by_severity,
            "latest": alerts[:5] if alerts else [],
        }

    def _map_alert_type(self, alert_type: str) -> AttackType:
        mapping = {
            "prompt_injection": AttackType.PROMPT_INJECTION,
            "memory_poisoning": AttackType.MEMORY_POISONING,
            "tool_abuse": AttackType.TOOL_HIJACKING,
            "behavioral_anomaly": AttackType.UNKNOWN,
        }
        return mapping.get(alert_type, AttackType.UNKNOWN)

    def _map_severity(self, severity: str) -> AttackSeverity:
        mapping = {
            "critical": AttackSeverity.CRITICAL,
            "high": AttackSeverity.HIGH,
            "medium": AttackSeverity.MEDIUM,
            "low": AttackSeverity.LOW,
        }
        return mapping.get(severity, AttackSeverity.INFO)


alerts_service = AlertsService()
