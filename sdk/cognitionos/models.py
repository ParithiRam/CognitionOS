from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime
import uuid


class SDKAgentEvent(BaseModel):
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


class SDKAgentTrace(BaseModel):
    trace_id: str
    agent_id: str
    events: list[SDKAgentEvent]
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str = "running"
    error: Optional[str] = None
