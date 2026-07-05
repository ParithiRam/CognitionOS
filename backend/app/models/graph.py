from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
import uuid


class NodeType(str, Enum):
    AGENT = "Agent"
    USER = "User"
    PROMPT = "Prompt"
    MEMORY = "Memory"
    TOOL_CALL = "ToolCall"
    OUTPUT = "Output"
    DECISION = "Decision"
    METRIC = "Metric"
    SERVICE = "Service"
    REPOSITORY = "Repository"
    INCIDENT = "Incident"
    DEPLOYMENT = "Deployment"
    MCP_SERVER = "MCPServer"
    WORKFLOW = "Workflow"
    CUSTOMER = "Customer"
    PROJECT = "Project"
    DOCUMENT = "Document"


class RelationshipType(str, Enum):
    RECEIVED = "RECEIVED"
    USED_MEMORY = "USED_MEMORY"
    CALLED_TOOL = "CALLED_TOOL"
    GENERATED = "GENERATED"
    MADE_DECISION = "MADE_DECISION"
    IMPACTED = "IMPACTED"
    DEPENDS_ON = "DEPENDS_ON"
    TRIGGERED = "TRIGGERED"
    BELONGS_TO = "BELONGS_TO"
    CAUSED = "CAUSED"
    PRODUCED = "PRODUCED"
    CONSUMED_BY = "CONSUMED_BY"
    DERIVED_FROM = "DERIVED_FROM"
    INFLUENCED = "INFLUENCED"
    FAILED_DURING = "FAILED_DURING"


class GraphNode(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: NodeType
    properties: dict = {}
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    embedding: Optional[list[float]] = None


class GraphRelationship(BaseModel):
    source_id: str
    target_id: str
    type: RelationshipType
    properties: dict = {}
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AgentEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    agent_id: str
    agent_name: Optional[str] = None
    agent_type: Optional[str] = None
    framework: Optional[str] = None
    trace_id: str
    parent_event_id: Optional[str] = None
    event_type: str
    event_data: dict
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict = {}


class AgentTrace(BaseModel):
    trace_id: str
    agent_id: str
    events: list[AgentEvent]
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str = "completed"
    error: Optional[str] = None
    duration_ms: Optional[float] = None


class QueryRequest(BaseModel):
    query: str
    agent_id: Optional[str] = None
    time_range_hours: Optional[int] = 24
    max_depth: int = 5


class QueryResponse(BaseModel):
    answer: str
    trace_path: list[dict] = []
    confidence: float
    query_time_ms: float
    graph_nodes: list[dict] = []
    graph_edges: list[dict] = []


class GraphExplorerQuery(BaseModel):
    node_type: Optional[NodeType] = None
    agent_id: Optional[str] = None
    limit: int = 50
    offset: int = 0
    time_range_hours: Optional[int] = None
