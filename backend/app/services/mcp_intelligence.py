from app.core.analytics import analytics
from app.models.mcp import (
    MCPServerRegistration, MCPTool, MCPDependency,
    MCPDiscoveryResult, MCPQueryRequest, MCPQueryResponse,
    MCPServerStatus,
)
import structlog
import json
from datetime import datetime
from collections import defaultdict

logger = structlog.get_logger(__name__)


class MCPIntelligenceService:
    async def register_server(self, server: MCPServerRegistration) -> dict:
        analytics.db_insert_mcp_server(
            server_id=server.server_id,
            name=server.name,
            description=server.description,
            endpoint=server.endpoint,
            provider=server.provider,
            version=server.version,
            status=server.status.value,
            tools=json.dumps(server.tools),
            resource_categories=json.dumps(server.resource_categories),
            authentication_type=server.authentication_type,
            metadata=json.dumps(server.metadata),
        )
        for tool_name in server.tools:
            analytics.db_insert_mcp_tool(
                server_id=server.server_id,
                name=tool_name,
                description="",
                category="general",
            )
        logger.info("mcp server registered", name=server.name, tools=len(server.tools))
        return {"server_id": server.server_id, "status": "registered"}

    async def register_tool(self, tool: MCPTool) -> dict:
        analytics.db_insert_mcp_tool(
            server_id=tool.server_id,
            name=tool.name,
            description=tool.description,
            category=tool.category,
            input_schema=tool.input_schema,
            output_schema=tool.output_schema,
            dependencies=tool.dependencies,
        )
        return {"tool_id": tool.tool_id, "status": "registered"}

    async def discover(self, limit: int = 50) -> MCPDiscoveryResult:
        servers = analytics.db_get_mcp_servers(limit=limit)
        tools = analytics.db_get_mcp_tools(limit=limit)
        deps = []
        for t in tools:
            for dep in t.get("dependencies", []):
                deps.append(MCPDependency(source_tool_id=t["tool_id"], target_tool_id=dep))
        return MCPDiscoveryResult(
            servers=[MCPServerRegistration(**s) for s in servers if self._validate_server(s)],
            tools=[MCPTool(**t) for t in tools if self._validate_tool(t)],
            dependency_graph=deps,
            workflow_suggestions=self._generate_workflows(tools),
        )

    async def query_tools(self, request: MCPQueryRequest) -> MCPQueryResponse:
        tools = analytics.db_get_mcp_tools(limit=100)
        task_lower = request.task_description.lower()

        scored = []
        for t in tools:
            score = 0
            desc = t.get("description", "").lower()
            name = t.get("name", "").lower()
            cat = t.get("category", "").lower()
            if any(w in desc or w in name for w in task_lower.split()):
                score += 3
            if any(c in cat for c in request.agent_capabilities):
                score += 2
            scored.append((score, t))

        scored.sort(key=lambda x: -x[0])
        top = [s[1] for s in scored if s[0] > 0]

        return MCPQueryResponse(
            recommended_tools=[t["name"] for t in top[:5]],
            recommended_servers=list(set(t.get("server_id", "") for t in top[:5])),
            workflow=[t["name"] for t in top[:3]],
            reasoning=f"Found {len(top)} relevant tools matching task description",
        )

    async def get_server_details(self, server_id: str) -> dict:
        servers = analytics.db_get_mcp_servers(server_id=server_id)
        tools = analytics.db_get_mcp_tools(server_id=server_id)
        if not servers:
            return {"error": "server not found"}
        return {
            "server": servers[0],
            "tools": tools,
            "tool_count": len(tools),
        }

    async def get_tool_dependencies(self, tool_id: str) -> dict:
        tools = analytics.db_get_mcp_tools(tool_id=tool_id)
        all_tools = analytics.db_get_mcp_tools(limit=200)
        if not tools:
            return {"error": "tool not found"}
        t = tools[0]
        deps = [d for d in t.get("dependencies", [])]
        dependents = [dt["name"] for dt in all_tools if tool_id in dt.get("dependencies", [])]
        return {
            "tool": t,
            "depends_on": deps,
            "depended_by": dependents,
            "dependency_count": len(deps),
            "dependent_count": len(dependents),
        }

    async def update_server_status(self, server_id: str, status: str) -> dict:
        analytics.db_update_mcp_server_status(server_id, status)
        return {"server_id": server_id, "status": status}

    def _validate_server(self, s: dict) -> bool:
        return bool(s.get("server_id") and s.get("name"))

    def _validate_tool(self, t: dict) -> bool:
        return bool(t.get("tool_id") and t.get("name"))

    def _generate_workflows(self, tools: list[dict]) -> list[dict]:
        seen = set()
        workflows = []
        for t in tools:
            cat = t.get("category", "general")
            if cat not in seen and cat != "general":
                seen.add(cat)
                same_cat = [x["name"] for x in tools if x.get("category") == cat]
                if len(same_cat) > 1:
                    workflows.append({
                        "category": cat,
                        "tools": same_cat,
                        "suggested_order": same_cat,
                    })
        return workflows


mcp_intelligence = MCPIntelligenceService()
