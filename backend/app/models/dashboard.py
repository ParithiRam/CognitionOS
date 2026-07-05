from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DashboardStats(BaseModel):
    total_agents: int = 0
    total_events: int = 0
    total_memories: int = 0
    active_alerts: int = 0
    critical_alerts: int = 0
    total_deployments: int = 0
    total_incidents: int = 0
    total_mcp_servers: int = 0
    total_mcp_tools: int = 0
    events_last_hour: int = 0
    events_last_24h: int = 0
    agents_active_last_hour: int = 0


class EventMetrics(BaseModel):
    event_type_distribution: dict = {}
    event_timeline: list[dict] = []
    agent_performance: list[dict] = []
    error_rate: float = 0.0
    avg_response_time_ms: float = 0.0


class AlertMetrics(BaseModel):
    total: int = 0
    by_severity: dict = {}
    by_type: dict = {}
    trend: list[dict] = []
    top_agents_by_alerts: list[dict] = []


class MemoryMetrics(BaseModel):
    total_memories: int = 0
    avg_influence: float = 0.0
    avg_freshness: float = 0.0
    stale_memories: int = 0
    high_risk_memories: int = 0


class BusinessMetrics(BaseModel):
    total_revenue_tracked: float = 0.0
    customers_tracked: int = 0
    churn_rate: float = 0.0
    insights_generated: int = 0


class FullDashboard(BaseModel):
    stats: DashboardStats = DashboardStats()
    event_metrics: EventMetrics = EventMetrics()
    alert_metrics: AlertMetrics = AlertMetrics()
    memory_metrics: MemoryMetrics = MemoryMetrics()
    business_metrics: BusinessMetrics = BusinessMetrics()
    top_agents: list[dict] = []
    recent_alerts: list[dict] = []
    predictions: list[dict] = []
    system_health: str = "healthy"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
