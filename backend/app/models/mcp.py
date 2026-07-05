from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid


class MCPServerStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"
    DEPRECATED = "deprecated"


class MCPServerRegistration(BaseModel):
    server_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str = ""
    endpoint: str
    provider: str = "custom"
    version: str = "1.0.0"
    status: MCPServerStatus = MCPServerStatus.ACTIVE
    tools: list[str] = []
    resource_categories: list[str] = []
    authentication_type: str = "none"
    metadata: dict = {}
    registered_at: datetime = Field(default_factory=datetime.utcnow)
    last_seen: datetime = Field(default_factory=datetime.utcnow)


class MCPTool(BaseModel):
    tool_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    server_id: str
    name: str
    description: str = ""
    input_schema: dict = {}
    output_schema: dict = {}
    category: str = "general"
    dependencies: list[str] = []
    usage_count: int = 0
    avg_response_time_ms: float = 0.0
    error_rate: float = 0.0
    last_called: Optional[datetime] = None


class MCPDependency(BaseModel):
    source_tool_id: str
    target_tool_id: str
    relationship: str = "depends_on"
    weight: float = 1.0


class MCPDiscoveryResult(BaseModel):
    tools: list[MCPTool] = []
    servers: list[MCPServerRegistration] = []
    dependency_graph: list[MCPDependency] = []
    workflow_suggestions: list[dict] = []


class MCPQueryRequest(BaseModel):
    task_description: str
    agent_capabilities: list[str] = []


class MCPQueryResponse(BaseModel):
    recommended_tools: list[str] = []
    recommended_servers: list[str] = []
    workflow: list[str] = []
    reasoning: str = ""
