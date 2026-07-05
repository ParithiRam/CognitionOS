from fastapi import APIRouter
from app.services.coordination_service import coordination
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/coordination", tags=["Multi-Agent Coordination"])


@router.get("/graph")
async def get_coordination_graph(depth: int = 3):
    return await coordination.get_agent_coordination_graph(depth)


@router.get("/agents/{agent_id}/dependencies")
async def get_agent_dependencies(agent_id: str):
    return await coordination.get_agent_dependencies(agent_id)


@router.get("/bottlenecks")
async def get_bottlenecks():
    return await coordination.detect_bottlenecks()


@router.get("/traces/{trace_id}/timeline")
async def get_workflow_timeline(trace_id: str):
    return await coordination.get_workflow_timeline(trace_id)
