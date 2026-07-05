from fastapi import APIRouter
from app.services.predictive_intelligence import predictive_intelligence
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/predict", tags=["Predictive Intelligence"])


@router.get("/")
async def get_predictions():
    return await predictive_intelligence.generate_predictions()


@router.get("/agents/{agent_id}/risk")
async def get_agent_risk(agent_id: str):
    return await predictive_intelligence.assess_agent_risk(agent_id)


@router.get("/memory/{memory_id}/decay")
async def predict_memory_decay(memory_id: str):
    return await predictive_intelligence.predict_memory_decay(memory_id)
