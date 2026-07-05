from app.core.analytics import analytics
from app.models.company import (
    BusinessEntity, Customer360, RevenueAnalysis,
    BusinessInsight, CompanyIntelligenceQuery, CompanyIntelligenceResponse,
    DataSource,
)
import structlog
import json
from datetime import datetime, timedelta
from collections import defaultdict

logger = structlog.get_logger(__name__)


class CompanyIntelligenceService:
    async def ingest_entity(self, entity: BusinessEntity) -> dict:
        analytics.db_insert_business_entity(
            entity_id=entity.entity_id,
            entity_type=entity.entity_type,
            source=entity.source.value,
            name=entity.name,
            properties=json.dumps(entity.properties),
        )
        return {"entity_id": entity.entity_id, "status": "ingested"}

    async def get_customer_360(self, customer_id: str) -> Customer360:
        entities = analytics.db_get_business_entities(
            entity_type="customer",
            limit=50,
        )
        events = analytics.db_get_business_entities(
            entity_type="revenue_event",
            limit=100,
        )
        customer_entities = [e for e in entities if e.get("name", "").lower() == customer_id.lower() or e.get("entity_id") == customer_id]
        customer_events = [e for e in events if customer_id in str(e.get("properties", {}))]

        total_rev = sum(
            e.get("properties", {}).get("amount", 0) if isinstance(e.get("properties"), dict) else 0
            for e in customer_events
        )

        return Customer360(
            customer_id=customer_id,
            name=customer_id,
            total_revenue=total_rev,
            status="active",
            churn_risk=self._calculate_churn_risk(customer_entities, customer_events),
            recent_events=customer_events[-10:],
            revenue_trend=self._build_revenue_trend(customer_events),
        )

    async def get_revenue_analysis(self, days: int = 30) -> RevenueAnalysis:
        cutoff = (datetime.utcnow() - timedelta(days=days)).isoformat()
        events = analytics.db_get_business_entities(
            entity_type="revenue_event",
            since=cutoff,
            limit=500,
        )
        total = 0
        by_source = defaultdict(float)
        customers_seen = set()
        for e in events:
            props = e.get("properties", {})
            if isinstance(props, str):
                try:
                    props = json.loads(props)
                except Exception:
                    props = {}
            amount = props.get("amount", 0) if isinstance(props, dict) else 0
            total += amount
            source = e.get("source", "unknown")
            by_source[source] += amount
            cid = props.get("customer_id", "") if isinstance(props, dict) else ""
            if cid:
                customers_seen.add(cid)

        return RevenueAnalysis(
            period=f"last_{days}_days",
            total_revenue=total,
            mrr=total / max(days / 30, 1),
            arr=total / max(days / 365, 1),
            new_customers=len(customers_seen),
            revenue_by_source=dict(by_source),
            revenue_trend=self._build_revenue_trend(events),
        )

    async def generate_insights(self, query: CompanyIntelligenceQuery) -> CompanyIntelligenceResponse:
        entities = analytics.db_get_business_entities(limit=200)
        events = analytics.db_get_business_entities(entity_type="revenue_event", limit=200)

        insights = []
        churn_indicators = self._detect_churn_signals(entities, events)
        if churn_indicators:
            insights.append(BusinessInsight(
                category="churn",
                title="Churn risk detected",
                description=churn_indicators[:500],
                severity="warning",
                confidence=0.7,
            ))

        growth_signals = self._detect_growth_signals(events)
        if growth_signals:
            insights.append(BusinessInsight(
                category="growth",
                title="Growth opportunity identified",
                description=growth_signals[:500],
                severity="info",
                confidence=0.6,
            ))

        return CompanyIntelligenceResponse(
            answer=self._synthesize_answer(query.question, entities, events, insights),
            insights=insights,
            evidence=[{"type": e.get("entity_type"), "source": e.get("source"), "name": e.get("name")} for e in entities[:5]],
            confidence=0.75,
        )

    def _calculate_churn_risk(self, entities: list[dict], events: list[dict]) -> float:
        if not events:
            return 0.0
        recent = [e for e in events if self._is_recent(e, 30)]
        if len(recent) < 2 and len(entities) > 0:
            return 0.5
        return 0.1

    def _is_recent(self, entity: dict, days: int) -> bool:
        ts = entity.get("ingested_at") or entity.get("updated_at")
        if ts:
            try:
                dt = datetime.fromisoformat(ts) if isinstance(ts, str) else ts
                return (datetime.utcnow() - dt).days <= days
            except Exception:
                pass
        return True

    def _build_revenue_trend(self, events: list[dict]) -> list[dict]:
        trend = defaultdict(float)
        for e in events:
            ts = e.get("ingested_at") or e.get("updated_at", "")
            day = ts[:10] if isinstance(ts, str) else str(datetime.utcnow().date())
            props = e.get("properties", {})
            if isinstance(props, str):
                try:
                    props = json.loads(props)
                except Exception:
                    props = {}
            amount = props.get("amount", 0) if isinstance(props, dict) else 0
            trend[day] += amount
        return [{"date": d, "amount": a} for d, a in sorted(trend.items())]

    def _detect_churn_signals(self, entities: list[dict], events: list[dict]) -> str:
        signals = []
        recent_events_count = sum(1 for e in events if self._is_recent(e, 60))
        if recent_events_count < 5:
            signals.append("Low recent activity")
        return "; ".join(signals) if signals else ""

    def _detect_growth_signals(self, events: list[dict]) -> str:
        n = len(events)
        if n > 10:
            return f"High volume of {n} revenue events detected"
        return ""

    def _synthesize_answer(self, question: str, entities: list[dict], events: list[dict], insights: list[BusinessInsight]) -> str:
        q = question.lower()
        if "churn" in q:
            churn_insights = [i for i in insights if i.category == "churn"]
            if churn_insights:
                return f"Churn analysis: {churn_insights[0].description}. Total customers tracked: {len(set(e.get('name','') for e in entities if e.get('entity_type') == 'customer'))}"
            return "No significant churn signals detected."
        if "revenue" in q or "money" in q:
            total = sum(
                e.get("properties", {}).get("amount", 0) if isinstance(e.get("properties"), dict) else 0
                for e in events
            )
            return f"Total tracked revenue: ${total:,.2f} across {len(events)} events from {len(set(e.get('source','') for e in events))} sources."
        return f"Analyzed {len(entities)} business entities and {len(events)} events. Generated {len(insights)} insights."


company_intelligence = CompanyIntelligenceService()
