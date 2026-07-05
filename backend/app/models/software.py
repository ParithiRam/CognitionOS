from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid


class RepositoryProvider(str, Enum):
    GITHUB = "github"
    GITLAB = "gitlab"
    BITBUCKET = "bitbucket"


class DeploymentStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


class IncidentSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Repository(BaseModel):
    repo_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    provider: RepositoryProvider = RepositoryProvider.GITHUB
    url: str
    owner: str = ""
    description: str = ""
    default_branch: str = "main"
    language: str = ""
    services: list[str] = []
    connected_at: datetime = Field(default_factory=datetime.utcnow)


class Deployment(BaseModel):
    deployment_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    repo_id: str
    commit_sha: str = ""
    branch: str = "main"
    environment: str = "production"
    status: DeploymentStatus = DeploymentStatus.PENDING
    triggered_by: str = ""
    duration_seconds: float = 0.0
    rollback_commit: Optional[str] = None
    metadata: dict = {}
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


class Incident(BaseModel):
    incident_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str = ""
    severity: IncidentSeverity = IncidentSeverity.MEDIUM
    service: str = ""
    deployment_id: Optional[str] = None
    repo_id: Optional[str] = None
    root_cause: str = ""
    impact_metrics: dict = {}
    detected_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    duration_minutes: float = 0.0


class ServiceHealth(BaseModel):
    service_name: str
    status: str = "healthy"
    last_deployment: Optional[Deployment] = None
    active_incidents: list[Incident] = []
    uptime_percentage: float = 99.9
    recent_errors: int = 0
    error_rate: float = 0.0


class SoftwareGraphRequest(BaseModel):
    repo_id: Optional[str] = None
    time_range_hours: int = 168
    max_depth: int = 5


class SoftwareGraphResponse(BaseModel):
    repositories: list[Repository] = []
    deployments: list[Deployment] = []
    incidents: list[Incident] = []
    services: list[ServiceHealth] = []
    causality_chains: list[dict] = []
