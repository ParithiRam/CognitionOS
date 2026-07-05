from app.core.analytics import analytics
from app.models.software import (
    Repository, Deployment, Incident, ServiceHealth,
    SoftwareGraphRequest, SoftwareGraphResponse,
    DeploymentStatus, IncidentSeverity, RepositoryProvider,
)
import structlog
import json
from datetime import datetime, timedelta

logger = structlog.get_logger(__name__)


class SoftwareIntelligenceService:
    async def register_repository(self, repo: Repository) -> dict:
        analytics.db_insert_repository(
            repo_id=repo.repo_id,
            name=repo.name,
            provider=repo.provider.value,
            url=repo.url,
            owner=repo.owner,
            description=repo.description,
            default_branch=repo.default_branch,
            language=repo.language,
            services=json.dumps(repo.services),
        )
        logger.info("repository registered", name=repo.name, provider=repo.provider.value)
        return {"repo_id": repo.repo_id, "status": "registered"}

    async def record_deployment(self, deployment: Deployment) -> dict:
        analytics.db_insert_deployment(
            deployment_id=deployment.deployment_id,
            repo_id=deployment.repo_id,
            commit_sha=deployment.commit_sha,
            branch=deployment.branch,
            environment=deployment.environment,
            status=deployment.status.value,
            triggered_by=deployment.triggered_by,
            duration_seconds=deployment.duration_seconds,
            metadata=json.dumps(deployment.metadata),
        )
        logger.info(
            "deployment recorded",
            repo=deployment.repo_id,
            environment=deployment.environment,
            status=deployment.status.value,
        )
        return {"deployment_id": deployment.deployment_id, "status": "recorded"}

    async def report_incident(self, incident: Incident) -> dict:
        analytics.db_insert_incident(
            incident_id=incident.incident_id,
            title=incident.title,
            description=incident.description,
            severity=incident.severity.value,
            service=incident.service,
            deployment_id=incident.deployment_id,
            repo_id=incident.repo_id,
            root_cause=incident.root_cause,
            impact_metrics=json.dumps(incident.impact_metrics),
        )
        logger.warning(
            "incident reported",
            title=incident.title,
            severity=incident.severity.value,
            service=incident.service,
        )
        return {"incident_id": incident.incident_id, "status": "reported"}

    async def resolve_incident(self, incident_id: str) -> dict:
        analytics.db_resolve_incident(incident_id)
        return {"incident_id": incident_id, "status": "resolved"}

    async def get_software_graph(self, request: SoftwareGraphRequest) -> SoftwareGraphResponse:
        repos = analytics.db_get_repositories(
            repo_id=request.repo_id, limit=50
        )
        cutoff = (datetime.utcnow() - timedelta(hours=request.time_range_hours)).isoformat()
        deployments = analytics.db_get_deployments(
            repo_id=request.repo_id,
            since=cutoff,
            limit=50,
        )
        incidents = analytics.db_get_incidents(
            repo_id=request.repo_id,
            since=cutoff,
            limit=50,
        )

        services_map = {}
        for inc in incidents:
            svc = inc.get("service", "unknown")
            if svc not in services_map:
                services_map[svc] = ServiceHealth(service_name=svc)
            services_map[svc].active_incidents.append(Incident(**inc))
            services_map[svc].status = "degraded"

        chains = self._build_causality_chains(deployments, incidents)

        return SoftwareGraphResponse(
            repositories=[Repository(**r) for r in repos],
            deployments=[Deployment(**d) for d in deployments],
            incidents=[Incident(**i) for i in incidents],
            services=list(services_map.values()),
            causality_chains=chains,
        )

    async def get_deployment_timeline(self, repo_id: str, limit: int = 20) -> list[dict]:
        deployments = analytics.db_get_deployments(repo_id=repo_id, limit=limit)
        return deployments

    async def get_service_health(self, service_name: str) -> ServiceHealth:
        incidents = analytics.db_get_incidents(service=service_name, limit=20)
        return ServiceHealth(
            service_name=service_name,
            active_incidents=[Incident(**i) for i in incidents if not i.get("resolved_at")],
            recent_errors=sum(1 for i in incidents if i.get("severity") in ("critical", "high")),
            status="degraded" if any(not i.get("resolved_at") for i in incidents) else "healthy",
        )

    def _build_causality_chains(self, deployments: list[dict], incidents: list[dict]) -> list[dict]:
        chains = []
        for inc in incidents:
            dep_id = inc.get("deployment_id")
            if dep_id:
                dep = next((d for d in deployments if d["deployment_id"] == dep_id), None)
                if dep:
                    chains.append({
                        "incident": inc.get("title", ""),
                        "deployment": dep.get("commit_sha", "")[:8],
                        "environment": dep.get("environment", ""),
                        "service": inc.get("service", ""),
                        "severity": inc.get("severity", ""),
                        "root_cause": inc.get("root_cause", ""),
                    })
        return chains


software_intelligence = SoftwareIntelligenceService()
