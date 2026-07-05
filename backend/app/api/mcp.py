from fastapi import APIRouter, HTTPException
from app.services.mcp_intelligence import mcp_intelligence
from app.models.mcp import (
    MCPServerRegistration, MCPTool, MCPQueryRequest,
)
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/mcp", tags=["MCP Intelligence"])


@router.post("/servers/register")
async def register_server(server: MCPServerRegistration):
    return await mcp_intelligence.register_server(server)


@router.post("/tools/register")
async def register_tool(tool: MCPTool):
    return await mcp_intelligence.register_tool(tool)


@router.get("/discover")
async def discover_mcp(limit: int = 50):
    return await mcp_intelligence.discover(limit)


@router.post("/query")
async def query_mcp(request: MCPQueryRequest):
    return await mcp_intelligence.query_tools(request)


@router.get("/servers/{server_id}")
async def get_server(server_id: str):
    result = await mcp_intelligence.get_server_details(server_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.get("/tools/{tool_id}/dependencies")
async def get_tool_dependencies(tool_id: str):
    return await mcp_intelligence.get_tool_dependencies(tool_id)


@router.put("/servers/{server_id}/status")
async def update_server_status(server_id: str, status: str):
    return await mcp_intelligence.update_server_status(server_id, status)
