from fastapi import APIRouter, Query
from app.services.memory_observatory import memory_observatory
from app.models.memory import MemoryInfluenceRequest, MemoryObservatoryQuery
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/memory", tags=["Memory Observatory"])


@router.get("/observatory")
async def get_memory_observatory(
    min_influence: float = 0.0,
    max_risk: float = 1.0,
    agent_id: str = None,
    sort_by: str = "influence_score",
    limit: int = 50,
    offset: int = 0,
):
    result = await memory_observatory.query_observatory(MemoryObservatoryQuery(
        min_influence=min_influence, max_risk=max_risk, agent_id=agent_id,
        sort_by=sort_by, limit=limit, offset=offset,
    ))
    return result


@router.get("/influence/{memory_id}")
async def get_memory_influence(memory_id: str):
    return await memory_observatory.get_memory_influence(memory_id)


@router.get("/propagation/{memory_id}")
async def get_memory_propagation(memory_id: str):
    return await memory_observatory.analyze_memory_propagation(memory_id)


@router.get("/health")
async def get_memory_health():
    return await memory_observatory.get_health_report()
