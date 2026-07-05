from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid


class RiskCategory(str, Enum):
    AGENT_FAILURE = "agent_failure"
    MEMORY_DECAY = "memory_decay"
    SECURITY_BREACH = "security_breach"
    SERVICE_OUTAGE = "service_outage"
    PERFORMANCE_DEGRADATION = "performance_degradation"
    CUSTOMER_CHURN = "customer_churn"
    REVENUE_IMPACT = "revenue_impact"


class Prediction(BaseModel):
    prediction_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: RiskCategory
    title: str
    description: str = ""
    probability: float = 0.0
    impact_score: float = 0.0
    risk_score: float = 0.0
    time_horizon: str = "24h"
    related_entities: list[str] = []
    signals: list[str] = []
    recommended_action: str = ""
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class AgentRiskAssessment(BaseModel):
    agent_id: str
    failure_probability: float = 0.0
    error_rate_trend: str = "stable"
    performance_score: float = 1.0
    security_risk: float = 0.0
    memory_staleness_risk: float = 0.0
    tool_reliability_risk: float = 0.0
    recommendations: list[str] = []


class MemoryDecayPrediction(BaseModel):
    memory_id: str
    content_preview: str = ""
    current_freshness: float = 1.0
    estimated_decay_rate: float = 0.0
    days_to_stale: float = 30.0
    criticality: str = "low"
    recommended_action: str = ""


class ServiceOutagePrediction(BaseModel):
    service_name: str
    failure_probability: float = 0.0
    leading_indicators: list[str] = []
    error_rate_trend: str = "stable"
    deployment_risk: float = 0.0
    estimated_time_to_failure: Optional[str] = None


class PredictionsResponse(BaseModel):
    predictions: list[Prediction] = []
    agent_risks: list[AgentRiskAssessment] = []
    memory_decays: list[MemoryDecayPrediction] = []
    service_outages: list[ServiceOutagePrediction] = []
    top_risk: Optional[Prediction] = None
    generated_at: datetime = Field(default_factory=datetime.utcnow)
