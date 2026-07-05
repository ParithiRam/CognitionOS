from fastapi import APIRouter, HTTPException
from app.models.events import IngestEvent, BatchIngestRequest
from app.models.graph import AgentEvent
from app.services.graph_service import graph_service
from app.services.security_scanner import security_scanner
from app.core.kafka import producer
from app.config import settings
import structlog
from datetime import datetime

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/events", tags=["Events"])


@router.post("/ingest")
async def ingest_event(event: IngestEvent):
    agent_event = AgentEvent(
        agent_id=event.agent_id,
        agent_name=event.agent_name,
        agent_type=event.agent_type,
        framework=event.framework,
        trace_id=event.trace_id or event.agent_id,
        parent_event_id=event.parent_event_id,
        event_type=event.event_type,
        event_data=event.event_data,
        timestamp=event.timestamp or datetime.utcnow(),
        metadata=event.metadata,
    )

    try:
        event_id = await graph_service.store_event(agent_event)
    except Exception as e:
        logger.error("failed to store event in graph", error=str(e))
        raise HTTPException(status_code=500, detail=f"Graph storage failed: {e}")

    try:
        producer.send(
            settings.kafka_agent_events_topic,
            key=agent_event.agent_id,
            value=agent_event.model_dump(mode="json"),
        )
    except Exception as e:
        logger.warning("kafka send failed", error=str(e))

    try:
        alerts = await security_scanner.scan_event(agent_event)
        if alerts:
            logger.info("security alerts generated", count=len(alerts))
    except Exception as e:
        logger.warning("security scan failed", error=str(e))

    return {
        "status": "ok",
        "event_id": event_id,
        "trace_id": agent_event.trace_id,
        "security_alerts": len(locals().get("alerts", [])),
    }


@router.post("/ingest/batch")
async def ingest_batch(request: BatchIngestRequest):
    results = []
    for event in request.events:
        result = await ingest_event(event)
        results.append(result)
    return {"status": "ok", "processed": len(results), "results": results}
