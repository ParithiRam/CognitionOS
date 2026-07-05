from fastapi import APIRouter
from app.services.advanced_security import advanced_security
from app.services.alerts_service import alerts_service
from app.models.security_advanced import SecurityEvent
from app.models.events import SecurityAlert
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/security", tags=["Advanced Security"])


@router.post("/events/report")
async def report_security_event(event: SecurityEvent):
    return await advanced_security.report_security_event(event)


@router.get("/dashboard")
async def get_security_dashboard():
    return await advanced_security.get_dashboard()


@router.get("/events/{event_id}/propagation")
async def get_attack_propagation(event_id: str):
    return await advanced_security.get_attack_propagation(event_id)


@router.get("/memory/{memory_id}/poisoning")
async def analyze_memory_poisoning(memory_id: str):
    return await advanced_security.analyze_memory_poisoning(memory_id)


@router.get("/agents/{agent_id}/threat-profile")
async def get_agent_threat_profile(agent_id: str):
    return await advanced_security.get_agent_threat_profile(agent_id)


@router.post("/events/{event_id}/mitigate")
async def mitigate_event(event_id: str, action: str = "manual review"):
    return await advanced_security.mitigate_event(event_id, action)


@router.get("/alerts")
async def get_alerts(alert_type: str = "", severity: str = "", limit: int = 50):
    return await alerts_service.get_alerts(alert_type, severity, limit)


@router.post("/alerts/{alert_id}/promote")
async def promote_alert(alert_id: str):
    return await alerts_service.promote_to_security_event(alert_id)


@router.get("/alerts/summary")
async def get_alert_summary():
    return await alerts_service.get_alert_summary()
