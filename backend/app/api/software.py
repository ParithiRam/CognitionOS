from fastapi import APIRouter, HTTPException
from app.services.software_intelligence import software_intelligence
from app.models.software import (
    Repository, Deployment, Incident, SoftwareGraphRequest,
)
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/software", tags=["Software Intelligence"])


@router.post("/repositories/register")
async def register_repository(repo: Repository):
    return await software_intelligence.register_repository(repo)


@router.post("/deployments/record")
async def record_deployment(deployment: Deployment):
    return await software_intelligence.record_deployment(deployment)


@router.post("/incidents/report")
async def report_incident(incident: Incident):
    return await software_intelligence.report_incident(incident)


@router.post("/incidents/{incident_id}/resolve")
async def resolve_incident(incident_id: str):
    return await software_intelligence.resolve_incident(incident_id)


@router.post("/graph")
async def get_software_graph(request: SoftwareGraphRequest):
    return await software_intelligence.get_software_graph(request)


@router.get("/deployments/{repo_id}")
async def get_deployments(repo_id: str, limit: int = 20):
    return await software_intelligence.get_deployment_timeline(repo_id, limit)


@router.get("/services/{service_name}/health")
async def get_service_health(service_name: str):
    return await software_intelligence.get_service_health(service_name)
