from fastapi import APIRouter
from app.services.company_intelligence import company_intelligence
from app.models.company import (
    BusinessEntity, CompanyIntelligenceQuery, Customer360,
)
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/company", tags=["Company Intelligence"])


@router.post("/ingest")
async def ingest_entity(entity: BusinessEntity):
    return await company_intelligence.ingest_entity(entity)


@router.get("/customers/{customer_id}/360")
async def get_customer_360(customer_id: str):
    return await company_intelligence.get_customer_360(customer_id)


@router.get("/revenue")
async def get_revenue_analysis(days: int = 30):
    return await company_intelligence.get_revenue_analysis(days)


@router.post("/insights")
async def generate_insights(query: CompanyIntelligenceQuery):
    return await company_intelligence.generate_insights(query)
