from fastapi import APIRouter
from app.services.dashboard_service import dashboard_service
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/")
async def get_dashboard():
    return await dashboard_service.get_full_dashboard()


@router.get("/stats")
async def get_dashboard_stats():
    return await dashboard_service.get_stats()
