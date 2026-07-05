from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid


class MemoryScore(BaseModel):
    memory_id: str
    content_preview: str
    agent_ids: list[str] = []
    influence_score: float = 0.0
    usage_count: int = 0
    trust_score: float = 1.0
    freshness_score: float = 1.0
    risk_score: float = 0.0
    last_accessed: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    propagation_count: int = 0
    affected_decisions: int = 0


class MemoryInfluenceRequest(BaseModel):
    memory_id: str


class MemoryInfluenceResponse(BaseModel):
    memory_id: str
    influence_chain: list[dict] = []
    direct_agents: list[str] = []
    downstream_agents: list[str] = []
    total_decisions_influenced: int = 0
    risk_level: str = "low"


class MemoryObservatoryQuery(BaseModel):
    min_influence: float = 0.0
    max_risk: float = 1.0
    agent_id: Optional[str] = None
    sort_by: str = "influence_score"
    limit: int = 50
    offset: int = 0


class MemoryObservatoryResponse(BaseModel):
    memories: list[MemoryScore] = []
    total: int = 0
    top_influencers: list[MemoryScore] = []
    stale_memories: list[MemoryScore] = []
    high_risk_memories: list[MemoryScore] = []


class MemoryHealthReport(BaseModel):
    total_memories: int = 0
    active_memories: int = 0
    stale_memories: int = 0
    high_risk_memories: int = 0
    avg_influence_score: float = 0.0
    avg_trust_score: float = 0.0
    avg_freshness_score: float = 0.0
    memory_distribution_by_agent: dict = {}
    top_most_influential: list[MemoryScore] = []
    recently_added: list[MemoryScore] = []
