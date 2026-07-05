from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid


class DataSource(str, Enum):
    STRIPE = "stripe"
    SALESFORCE = "salesforce"
    HUBSPOT = "hubspot"
    NOTION = "notion"
    SLACK = "slack"
    JIRA = "jira"
    GOOGLE_ANALYTICS = "google_analytics"
    CUSTOM = "custom"


class BusinessEntity(BaseModel):
    entity_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    entity_type: str  # customer, revenue_event, contract, lead, deal, ticket, document, meeting
    source: DataSource
    name: str = ""
    properties: dict = {}
    ingested_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Customer360(BaseModel):
    customer_id: str
    name: str = ""
    total_revenue: float = 0.0
    plan: str = ""
    status: str = "active"
    churn_risk: float = 0.0
    sentiment_score: float = 0.0
    support_tickets: int = 0
    active_contracts: list[dict] = []
    recent_events: list[dict] = []
    revenue_trend: list[dict] = []
    product_usage: dict = {}
    agent_interactions: int = 0


class RevenueAnalysis(BaseModel):
    period: str = "last_30_days"
    total_revenue: float = 0.0
    mrr: float = 0.0
    arr: float = 0.0
    churn_rate: float = 0.0
    expansion_revenue: float = 0.0
    contraction_revenue: float = 0.0
    new_customers: int = 0
    lost_customers: int = 0
    revenue_by_source: dict = {}
    revenue_trend: list[dict] = []
    top_customers: list[dict] = []


class BusinessInsight(BaseModel):
    insight_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: str  # churn, growth, revenue, product, support
    title: str
    description: str = ""
    severity: str = "info"
    confidence: float = 0.0
    related_entities: list[str] = []
    evidence_chain: list[dict] = []
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class CompanyIntelligenceQuery(BaseModel):
    question: str
    time_range_days: int = 30
    include_sources: list[str] = []


class CompanyIntelligenceResponse(BaseModel):
    answer: str
    insights: list[BusinessInsight] = []
    evidence: list[dict] = []
    confidence: float = 0.0
