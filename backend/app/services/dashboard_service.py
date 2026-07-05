from app.core.analytics import analytics
from app.models.dashboard import (
    DashboardStats, FullDashboard, EventMetrics,
    AlertMetrics, MemoryMetrics, BusinessMetrics,
)
from app.services.memory_observatory import memory_observatory
from app.models.memory import MemoryObservatoryQuery
import structlog
from datetime import datetime, timedelta

logger = structlog.get_logger(__name__)


class DashboardService:
    async def get_full_dashboard(self) -> FullDashboard:
        stats = await self._compute_stats()
        event_metrics = await self._compute_event_metrics()
        alert_metrics = await self._compute_alert_metrics()
        memory_metrics = await self._compute_memory_metrics()
        business_metrics = await self._compute_business_metrics()

        return FullDashboard(
            stats=stats,
            event_metrics=event_metrics,
            alert_metrics=alert_metrics,
            memory_metrics=memory_metrics,
            business_metrics=business_metrics,
            top_agents=analytics.get_top_agents(limit=5),
            recent_alerts=self._get_recent_alerts(),
            predictions=self._get_recent_predictions(),
            system_health=self._assess_health(stats, alert_metrics),
        )

    async def get_stats(self) -> DashboardStats:
        return await self._compute_stats()

    async def _compute_stats(self) -> DashboardStats:
        top = analytics.get_top_agents(limit=5, time_range_hours=1)
        top_24h = analytics.get_top_agents(limit=5, time_range_hours=24)
        events_24h = sum(a.get("event_count", 0) for a in top_24h)
        events_1h = sum(a.get("event_count", 0) for a in top)

        all_events = analytics.query_events(limit=10000)
        all_alerts = analytics.get_alerts(limit=100)

        return DashboardStats(
            total_agents=len(set(e.get("agent_id", "") for e in all_events)),
            total_events=len(all_events),
            total_memories=len([e for e in all_events if e.get("event_type") == "memory_storage"]),
            active_alerts=len(all_alerts),
            critical_alerts=len([a for a in all_alerts if a.get("severity") in ("critical", "high")]),
            events_last_hour=events_1h,
            events_last_24h=events_24h,
            agents_active_last_hour=len(top),
        )

    async def _compute_event_metrics(self) -> EventMetrics:
        events = analytics.query_events(limit=1000)
        event_types = {}
        for e in events:
            et = e.get("event_type", "unknown")
            event_types[et] = event_types.get(et, 0) + 1

        errors = [e for e in events if e.get("event_type") == "error"]

        return EventMetrics(
            event_type_distribution=event_types,
            event_timeline=[{"type": k, "count": v} for k, v in event_types.items()],
            agent_performance=[
                {"agent_id": aid, "count": sum(1 for e in events if e.get("agent_id") == aid)}
                for aid in set(e.get("agent_id", "") for e in events)
            ][:10],
            error_rate=len(errors) / max(len(events), 1),
        )

    async def _compute_alert_metrics(self) -> AlertMetrics:
        alerts = analytics.get_alerts(limit=200)
        by_severity = {}
        by_type = {}
        for a in alerts:
            sev = a.get("severity", "unknown")
            typ = a.get("alert_type", a.get("attack_type", "unknown"))
            by_severity[sev] = by_severity.get(sev, 0) + 1
            by_type[typ] = by_type.get(typ, 0) + 1

        agent_alerts = defaultdict(int)
        for a in alerts:
            aid = a.get("source_agent_id")
            if aid:
                agent_alerts[aid] += 1

        return AlertMetrics(
            total=len(alerts),
            by_severity=by_severity,
            by_type=by_type,
            top_agents_by_alerts=[
                {"agent_id": aid, "count": c}
                for aid, c in sorted(agent_alerts.items(), key=lambda x: -x[1])[:5]
            ],
        )

    async def _compute_memory_metrics(self) -> MemoryMetrics:
        observatory = await memory_observatory.get_health_report()
        return MemoryMetrics(
            total_memories=observatory.total_memories,
            avg_influence=observatory.avg_influence_score,
            avg_freshness=observatory.avg_freshness_score,
            stale_memories=observatory.stale_memories,
            high_risk_memories=observatory.high_risk_memories,
        )

    async def _compute_business_metrics(self) -> BusinessMetrics:
        entities = analytics.db_get_business_entities(limit=200)
        customers = set(e.get("entity_id") for e in entities if e.get("entity_type") == "customer")
        revenue_events = [e for e in entities if e.get("entity_type") == "revenue_event"]
        total_rev = sum(
            e.get("properties", {}).get("amount", 0)
            if isinstance(e.get("properties"), dict) else 0
            for e in revenue_events
        )
        insights = analytics.db_get_business_insights(limit=20)
        return BusinessMetrics(
            total_revenue_tracked=total_rev,
            customers_tracked=len(customers),
            insights_generated=len(insights),
        )

    def _get_recent_alerts(self) -> list[dict]:
        return analytics.get_alerts(limit=10)

    def _get_recent_predictions(self) -> list[dict]:
        return analytics.db_get_predictions(limit=10)

    def _assess_health(self, stats: DashboardStats, alerts: AlertMetrics) -> str:
        critical_count = alerts.by_severity.get("critical", 0) + alerts.by_severity.get("high", 0)
        if critical_count > 5 or stats.critical_alerts > 10:
            return "critical"
        if critical_count > 0:
            return "degraded"
        return "healthy"


from collections import defaultdict
dashboard_service = DashboardService()
