from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid


class AttackType(str, Enum):
    PROMPT_INJECTION = "prompt_injection"
    MEMORY_POISONING = "memory_poisoning"
    TOOL_HIJACKING = "tool_hijacking"
    PERMISSION_ESCALATION = "permission_escalation"
    DATA_EXFILTRATION = "data_exfiltration"
    AGENT_TO_AGENT = "agent_to_agent_attack"
    UNKNOWN = "unknown"


class AttackSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class SecurityEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    attack_type: AttackType
    severity: AttackSeverity
    title: str
    description: str = ""
    source_agent_id: Optional[str] = None
    target_agent_ids: list[str] = []
    affected_memory_ids: list[str] = []
    affected_tool_names: list[str] = []
    propagation_path: list[dict] = []
    indicators: list[str] = []
    raw_evidence: dict = {}
    detected_at: datetime = Field(default_factory=datetime.utcnow)
    mitigated: bool = False
    mitigation_action: Optional[str] = None
    risk_score: float = 0.0


class AttackPropagation(BaseModel):
    source: dict
    propagation_chain: list[dict]
    total_agents_affected: int = 0
    total_memories_affected: int = 0
    total_decisions_impacted: int = 0
    containment_status: str = "active"
    estimated_damage: str = "unknown"


class MemoryPoisoningReport(BaseModel):
    memory_id: str
    content_preview: str = ""
    origin: str = "unknown"
    inserted_by: Optional[str] = None
    inserted_at: Optional[datetime] = None
    agents_that_retrieved: list[str] = []
    decisions_influenced: int = 0
    risk_score: float = 0.0
    propagation_depth: int = 0
    recommended_action: str = ""


class SecurityDashboard(BaseModel):
    total_alerts: int = 0
    critical_alerts: int = 0
    active_attacks: int = 0
    mitigated_attacks: int = 0
    top_attack_types: dict = {}
    agents_at_risk: list[str] = []
    recent_events: list[SecurityEvent] = []
    memory_poisoning_reports: list[MemoryPoisoningReport] = []
    risk_trend: list[dict] = []
