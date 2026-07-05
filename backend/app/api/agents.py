from fastapi import APIRouter, Query
from app.services.graph_service import graph_service
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/agents", tags=["Agents"])


@router.get("/")
async def list_agents(limit: int = 50, offset: int = 0):
    from app.models.graph import GraphExplorerQuery
    nodes, _ = await graph_service.query_graph(
        GraphExplorerQuery(limit=limit, offset=offset)
    )
    return {"agents": nodes, "total": len(nodes)}


@router.get("/{agent_id}")
async def get_agent(agent_id: str):
    summary = await graph_service.get_agent_summary(agent_id)
    if "error" in summary:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Agent not found")
    return summary


@router.get("/{agent_id}/traces")
async def get_agent_traces(
    agent_id: str, limit: int = Query(default=100, le=1000)
):
    events = await graph_service.get_agent_trace(agent_id, limit)
    return {"agent_id": agent_id, "events": events, "total": len(events)}


@router.get("/{agent_id}/impact")
async def get_agent_impact(agent_id: str, max_depth: int = 5):
    impact = await graph_service.get_downstream_impact(
        f"agent:{agent_id}", max_depth
    )
    return {"agent_id": agent_id, "impact_chains": impact}
