from fastapi import APIRouter
from app.models.graph import GraphExplorerQuery
from app.services.graph_service import graph_service
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/graph", tags=["Graph"])


@router.post("/explore")
async def explore_graph(query: GraphExplorerQuery):
    nodes, edges = await graph_service.query_graph(query)
    return {
        "nodes": nodes,
        "edges": edges,
        "node_count": len(nodes),
        "edge_count": len(edges),
    }


@router.get("/nodes/{node_id}/impact")
async def get_node_impact(node_id: str, max_depth: int = 5):
    chains = await graph_service.get_downstream_impact(node_id, max_depth)
    return {"node_id": node_id, "impact_chains": chains}


@router.get("/events/{event_id}/causality")
async def get_causality_chain(event_id: str, max_depth: int = 10):
    chains = await graph_service.build_causality_chain(event_id, max_depth)
    return {"event_id": event_id, "causality_chains": chains}
