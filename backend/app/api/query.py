from fastapi import APIRouter, HTTPException
from app.models.graph import QueryRequest
from app.services.query_engine import query_engine
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/query", tags=["Query"])


@router.post("/")
async def query_graph(request: QueryRequest):
    try:
        response = await query_engine.query(request)
        return response
    except Exception as e:
        logger.error("query failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
