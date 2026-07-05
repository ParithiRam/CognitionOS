from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid


class IngestEvent(BaseModel):
    agent_id: str
    agent_name: Optional[str] = None
    agent_type: Optional[str] = None
    framework: Optional[str] = None
    trace_id: Optional[str] = None
    parent_event_id: Optional[str] = None
    event_type: str
    event_data: dict
    timestamp: Optional[datetime] = None
    metadata: dict = {}


class BatchIngestRequest(BaseModel):
    events: list[IngestEvent]


class SecurityAlert(BaseModel):
    alert_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    severity: str
    alert_type: str
    description: str
    source_agent_id: Optional[str] = None
    affected_agent_ids: list[str] = []
    memory_id: Optional[str] = None
    prompt_text: Optional[str] = None
    tool_name: Optional[str] = None
    graph_path: list[dict] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    mitigated: bool = False
    mitigation_action: Optional[str] = None
