import sqlite3
import os
import json
import structlog
from datetime import datetime, timedelta
from typing import Optional
from pathlib import Path

logger = structlog.get_logger(__name__)

DB_DIR = Path.home() / ".cognitionos"
DB_PATH = DB_DIR / "analytics.db"


class SQLiteAnalytics:
    def __init__(self):
        self.conn: Optional[sqlite3.Connection] = None
        self._connected = False

    def connect(self):
        DB_DIR.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()
        self._connected = True
        logger.info("sqlite analytics connected", path=str(DB_PATH))

    def _init_schema(self):
        if not self.conn:
            return
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS agent_events (
                event_id TEXT PRIMARY KEY,
                agent_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                event_data TEXT,
                timestamp TEXT NOT NULL,
                trace_id TEXT,
                parent_event_id TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_events_agent ON agent_events(agent_id, timestamp);
            CREATE INDEX IF NOT EXISTS idx_events_trace ON agent_events(trace_id);

            CREATE TABLE IF NOT EXISTS agent_metrics (
                metric_id TEXT PRIMARY KEY,
                agent_id TEXT NOT NULL,
                metric_name TEXT NOT NULL,
                metric_value REAL NOT NULL,
                labels TEXT,
                timestamp TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_metrics_agent ON agent_metrics(agent_id, metric_name, timestamp);

            CREATE TABLE IF NOT EXISTS security_alerts (
                alert_id TEXT PRIMARY KEY,
                severity TEXT NOT NULL,
                alert_type TEXT NOT NULL,
                description TEXT,
                source_agent_id TEXT,
                tool_name TEXT,
                timestamp TEXT NOT NULL,
                mitigated INTEGER DEFAULT 0
            );
            CREATE INDEX IF NOT EXISTS idx_alerts_type ON security_alerts(alert_type, timestamp);

            CREATE TABLE IF NOT EXISTS mcp_servers (
                server_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT DEFAULT '',
                endpoint TEXT NOT NULL,
                provider TEXT DEFAULT 'custom',
                version TEXT DEFAULT '1.0.0',
                status TEXT DEFAULT 'active',
                tools TEXT DEFAULT '[]',
                resource_categories TEXT DEFAULT '[]',
                authentication_type TEXT DEFAULT 'none',
                metadata TEXT DEFAULT '{}',
                registered_at TEXT DEFAULT (datetime('now')),
                last_seen TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS mcp_tools (
                tool_id TEXT PRIMARY KEY,
                server_id TEXT NOT NULL,
                name TEXT NOT NULL,
                description TEXT DEFAULT '',
                category TEXT DEFAULT 'general',
                input_schema TEXT DEFAULT '{}',
                output_schema TEXT DEFAULT '{}',
                dependencies TEXT DEFAULT '[]',
                usage_count INTEGER DEFAULT 0,
                avg_response_time_ms REAL DEFAULT 0.0,
                error_rate REAL DEFAULT 0.0,
                registered_at TEXT DEFAULT (datetime('now'))
            );
            CREATE INDEX IF NOT EXISTS idx_mcp_tools_server ON mcp_tools(server_id);

            CREATE TABLE IF NOT EXISTS repositories (
                repo_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                provider TEXT DEFAULT 'github',
                url TEXT NOT NULL,
                owner TEXT DEFAULT '',
                description TEXT DEFAULT '',
                default_branch TEXT DEFAULT 'main',
                language TEXT DEFAULT '',
                services TEXT DEFAULT '[]',
                connected_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS deployments (
                deployment_id TEXT PRIMARY KEY,
                repo_id TEXT NOT NULL,
                commit_sha TEXT DEFAULT '',
                branch TEXT DEFAULT 'main',
                environment TEXT DEFAULT 'production',
                status TEXT DEFAULT 'pending',
                triggered_by TEXT DEFAULT '',
                duration_seconds REAL DEFAULT 0.0,
                metadata TEXT DEFAULT '{}',
                started_at TEXT DEFAULT (datetime('now')),
                completed_at TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_deployments_repo ON deployments(repo_id, started_at);

            CREATE TABLE IF NOT EXISTS incidents (
                incident_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                severity TEXT DEFAULT 'medium',
                service TEXT DEFAULT '',
                deployment_id TEXT,
                repo_id TEXT,
                root_cause TEXT DEFAULT '',
                impact_metrics TEXT DEFAULT '{}',
                detected_at TEXT DEFAULT (datetime('now')),
                resolved_at TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_incidents_service ON incidents(service, detected_at);

            CREATE TABLE IF NOT EXISTS business_entities (
                entity_id TEXT PRIMARY KEY,
                entity_type TEXT NOT NULL,
                source TEXT NOT NULL,
                name TEXT DEFAULT '',
                properties TEXT DEFAULT '{}',
                ingested_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now'))
            );
            CREATE INDEX IF NOT EXISTS idx_business_type ON business_entities(entity_type, source);

            CREATE TABLE IF NOT EXISTS business_insights (
                insight_id TEXT PRIMARY KEY,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                severity TEXT DEFAULT 'info',
                confidence REAL DEFAULT 0.0,
                related_entities TEXT DEFAULT '[]',
                evidence_chain TEXT DEFAULT '[]',
                generated_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS security_events (
                event_id TEXT PRIMARY KEY,
                attack_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                source_agent_id TEXT,
                target_agent_ids TEXT DEFAULT '[]',
                affected_memory_ids TEXT DEFAULT '[]',
                affected_tool_names TEXT DEFAULT '[]',
                propagation_path TEXT DEFAULT '[]',
                indicators TEXT DEFAULT '[]',
                raw_evidence TEXT DEFAULT '{}',
                detected_at TEXT DEFAULT (datetime('now')),
                mitigated INTEGER DEFAULT 0,
                mitigation_action TEXT,
                risk_score REAL DEFAULT 0.0
            );
            CREATE INDEX IF NOT EXISTS idx_security_type ON security_events(attack_type, detected_at);

            CREATE TABLE IF NOT EXISTS predictions (
                prediction_id TEXT PRIMARY KEY,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                probability REAL DEFAULT 0.0,
                impact_score REAL DEFAULT 0.0,
                risk_score REAL DEFAULT 0.0,
                time_horizon TEXT DEFAULT '24h',
                related_entities TEXT DEFAULT '[]',
                signals TEXT DEFAULT '[]',
                recommended_action TEXT DEFAULT '',
                generated_at TEXT DEFAULT (datetime('now'))
            );
        """)
        self.conn.commit()

    # ── Event methods ──

    def insert_event(self, event_id, agent_id, event_type, event_data, timestamp, trace_id, parent_event_id=None):
        if not self.conn:
            return
        self.conn.execute(
            """INSERT OR IGNORE INTO agent_events
               (event_id, agent_id, event_type, event_data, timestamp, trace_id, parent_event_id)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (event_id, agent_id, event_type, event_data, timestamp, trace_id, parent_event_id)
        )
        self.conn.commit()

    def query_events(self, agent_id=None, event_type=None, limit=100, offset=0, time_range_hours=None):
        if not self.conn:
            return []
        conditions, params = [], []
        if agent_id:
            conditions.append("agent_id = ?"); params.append(agent_id)
        if event_type:
            conditions.append("event_type = ?"); params.append(event_type)
        if time_range_hours:
            cutoff = (datetime.utcnow() - timedelta(hours=time_range_hours)).isoformat()
            conditions.append("timestamp >= ?"); params.append(cutoff)
        where = " AND ".join(conditions) if conditions else "1=1"
        rows = self.conn.execute(
            f"SELECT * FROM agent_events WHERE {where} ORDER BY timestamp DESC LIMIT ? OFFSET ?",
            params + [limit, offset]
        ).fetchall()
        return [dict(r) for r in rows]

    def query_metrics(self, agent_id, metric_name=None, limit=100):
        if not self.conn:
            return []
        conditions, params = ["agent_id = ?"], [agent_id]
        if metric_name:
            conditions.append("metric_name = ?"); params.append(metric_name)
        where = " AND ".join(conditions)
        rows = self.conn.execute(
            f"SELECT * FROM agent_metrics WHERE {where} ORDER BY timestamp DESC LIMIT ?",
            params + [limit]
        ).fetchall()
        return [dict(r) for r in rows]

    def get_event_counts_by_type(self, agent_id=None, time_range_hours=24):
        if not self.conn:
            return {}
        conditions, params = [], []
        if agent_id:
            conditions.append("agent_id = ?"); params.append(agent_id)
        cutoff = (datetime.utcnow() - timedelta(hours=time_range_hours)).isoformat()
        conditions.append("timestamp >= ?"); params.append(cutoff)
        where = " AND ".join(conditions)
        rows = self.conn.execute(
            f"SELECT event_type, COUNT(*) as count FROM agent_events WHERE {where} GROUP BY event_type", params
        ).fetchall()
        return {r["event_type"]: r["count"] for r in rows}

    def get_top_agents(self, limit=10, time_range_hours=24):
        if not self.conn:
            return []
        cutoff = (datetime.utcnow() - timedelta(hours=time_range_hours)).isoformat()
        rows = self.conn.execute(
            """SELECT agent_id, COUNT(*) as event_count,
                      COUNT(DISTINCT trace_id) as trace_count,
                      SUM(CASE WHEN event_type='error' THEN 1 ELSE 0 END) as error_count
               FROM agent_events WHERE timestamp >= ?
               GROUP BY agent_id ORDER BY event_count DESC LIMIT ?""",
            (cutoff, limit)
        ).fetchall()
        return [dict(r) for r in rows]

    # ── Alert methods ──

    def insert_alert(self, alert: dict):
        if not self.conn:
            return
        self.conn.execute(
            """INSERT OR IGNORE INTO security_alerts
               (alert_id, severity, alert_type, description, source_agent_id, tool_name, timestamp, mitigated)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (alert.get("alert_id"), alert.get("severity"), alert.get("alert_type"),
             alert.get("description"), alert.get("source_agent_id"),
             alert.get("tool_name"), alert.get("timestamp", datetime.utcnow().isoformat()),
             1 if alert.get("mitigated") else 0)
        )
        self.conn.commit()

    def get_alerts(self, alert_type=None, severity=None, limit=50):
        if not self.conn:
            return []
        conditions, params = [], []
        if alert_type:
            conditions.append("alert_type = ?"); params.append(alert_type)
        if severity:
            conditions.append("severity = ?"); params.append(severity)
        where = " AND ".join(conditions) if conditions else "1=1"
        rows = self.conn.execute(
            f"SELECT * FROM security_alerts WHERE {where} ORDER BY timestamp DESC LIMIT ?",
            params + [limit]
        ).fetchall()
        return [dict(r) for r in rows]

    # ── MCP methods ──

    def db_insert_mcp_server(self, server_id, name, description, endpoint, provider, version, status, tools, resource_categories, authentication_type, metadata):
        if not self.conn:
            return
        self.conn.execute(
            """INSERT OR REPLACE INTO mcp_servers
               (server_id, name, description, endpoint, provider, version, status, tools, resource_categories, authentication_type, metadata, last_seen)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))""",
            (server_id, name, description, endpoint, provider, version, status, tools, resource_categories, authentication_type, metadata)
        )
        self.conn.commit()

    def db_get_mcp_servers(self, server_id=None, limit=50):
        if not self.conn:
            return []
        if server_id:
            rows = self.conn.execute("SELECT * FROM mcp_servers WHERE server_id = ? ORDER BY registered_at DESC", (server_id,)).fetchall()
        else:
            rows = self.conn.execute(f"SELECT * FROM mcp_servers ORDER BY registered_at DESC LIMIT ?", (limit,)).fetchall()
        return [self._parse_json_fields(dict(r), ["tools", "resource_categories", "metadata"]) for r in rows]

    def db_update_mcp_server_status(self, server_id, status):
        if not self.conn:
            return
        self.conn.execute("UPDATE mcp_servers SET status = ?, last_seen = datetime('now') WHERE server_id = ?", (status, server_id))
        self.conn.commit()

    def db_insert_mcp_tool(self, server_id, name, description="", category="general", input_schema=None, output_schema=None, dependencies=None):
        if not self.conn:
            return
        import uuid
        tool_id = str(uuid.uuid4())
        self.conn.execute(
            """INSERT OR IGNORE INTO mcp_tools
               (tool_id, server_id, name, description, category, input_schema, output_schema, dependencies)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (tool_id, server_id, name, description, category,
             json.dumps(input_schema or {}), json.dumps(output_schema or {}),
             json.dumps(dependencies or []))
        )
        self.conn.commit()

    def db_get_mcp_tools(self, server_id=None, tool_id=None, limit=100):
        if not self.conn:
            return []
        if tool_id:
            rows = self.conn.execute("SELECT * FROM mcp_tools WHERE tool_id = ?", (tool_id,)).fetchall()
        elif server_id:
            rows = self.conn.execute("SELECT * FROM mcp_tools WHERE server_id = ? ORDER BY registered_at DESC", (server_id,)).fetchall()
        else:
            rows = self.conn.execute(f"SELECT * FROM mcp_tools ORDER BY registered_at DESC LIMIT ?", (limit,)).fetchall()
        return [self._parse_json_fields(dict(r), ["input_schema", "output_schema", "dependencies"]) for r in rows]

    # ── Repository / Deployment / Incident methods ──

    def db_insert_repository(self, repo_id, name, provider, url, owner, description, default_branch, language, services):
        if not self.conn:
            return
        self.conn.execute(
            """INSERT OR REPLACE INTO repositories
               (repo_id, name, provider, url, owner, description, default_branch, language, services)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (repo_id, name, provider, url, owner, description, default_branch, language, services)
        )
        self.conn.commit()

    def db_get_repositories(self, repo_id=None, limit=50):
        if not self.conn:
            return []
        if repo_id:
            rows = self.conn.execute("SELECT * FROM repositories WHERE repo_id = ?", (repo_id,)).fetchall()
        else:
            rows = self.conn.execute(f"SELECT * FROM repositories ORDER BY connected_at DESC LIMIT ?", (limit,)).fetchall()
        return [self._parse_json_fields(dict(r), ["services"]) for r in rows]

    def db_insert_deployment(self, deployment_id, repo_id, commit_sha, branch, environment, status, triggered_by, duration_seconds, metadata):
        if not self.conn:
            return
        self.conn.execute(
            """INSERT OR REPLACE INTO deployments
               (deployment_id, repo_id, commit_sha, branch, environment, status, triggered_by, duration_seconds, metadata, completed_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CASE WHEN ? IN ('success','failed','rolled_back') THEN datetime('now') ELSE NULL END)""",
            (deployment_id, repo_id, commit_sha, branch, environment, status, triggered_by, duration_seconds, metadata, status)
        )
        self.conn.commit()

    def db_get_deployments(self, repo_id=None, since=None, limit=50):
        if not self.conn:
            return []
        if repo_id and since:
            rows = self.conn.execute(
                "SELECT * FROM deployments WHERE repo_id = ? AND started_at >= ? ORDER BY started_at DESC LIMIT ?",
                (repo_id, since, limit)
            ).fetchall()
        elif repo_id:
            rows = self.conn.execute(
                "SELECT * FROM deployments WHERE repo_id = ? ORDER BY started_at DESC LIMIT ?",
                (repo_id, limit)
            ).fetchall()
        elif since:
            rows = self.conn.execute(
                "SELECT * FROM deployments WHERE started_at >= ? ORDER BY started_at DESC LIMIT ?",
                (since, limit)
            ).fetchall()
        else:
            rows = self.conn.execute(f"SELECT * FROM deployments ORDER BY started_at DESC LIMIT ?", (limit,)).fetchall()
        return [self._parse_json_fields(dict(r), ["metadata"]) for r in rows]

    def db_insert_incident(self, incident_id, title, description, severity, service, deployment_id=None, repo_id=None, root_cause="", impact_metrics="{}"):
        if not self.conn:
            return
        self.conn.execute(
            """INSERT OR REPLACE INTO incidents
               (incident_id, title, description, severity, service, deployment_id, repo_id, root_cause, impact_metrics)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (incident_id, title, description, severity, service, deployment_id, repo_id, root_cause, impact_metrics)
        )
        self.conn.commit()

    def db_get_incidents(self, incident_id=None, repo_id=None, service=None, since=None, limit=50):
        if not self.conn:
            return []
        conditions, params = [], []
        if incident_id:
            conditions.append("incident_id = ?"); params.append(incident_id)
        if repo_id:
            conditions.append("repo_id = ?"); params.append(repo_id)
        if service:
            conditions.append("service = ?"); params.append(service)
        if since:
            conditions.append("detected_at >= ?"); params.append(since)
        where = " AND ".join(conditions) if conditions else "1=1"
        rows = self.conn.execute(
            f"SELECT * FROM incidents WHERE {where} ORDER BY detected_at DESC LIMIT ?",
            params + [limit]
        ).fetchall()
        return [self._parse_json_fields(dict(r), ["impact_metrics"]) for r in rows]

    def db_resolve_incident(self, incident_id):
        if not self.conn:
            return
        self.conn.execute(
            "UPDATE incidents SET resolved_at = datetime('now') WHERE incident_id = ?",
            (incident_id,)
        )
        self.conn.commit()

    # ── Business entity methods ──

    def db_insert_business_entity(self, entity_id, entity_type, source, name, properties):
        if not self.conn:
            return
        self.conn.execute(
            """INSERT OR REPLACE INTO business_entities
               (entity_id, entity_type, source, name, properties, updated_at)
               VALUES (?, ?, ?, ?, ?, datetime('now'))""",
            (entity_id, entity_type, source, name, properties)
        )
        self.conn.commit()

    def db_get_business_entities(self, entity_type=None, source=None, since=None, limit=200):
        if not self.conn:
            return []
        conditions, params = [], []
        if entity_type:
            conditions.append("entity_type = ?"); params.append(entity_type)
        if source:
            conditions.append("source = ?"); params.append(source)
        if since:
            conditions.append("ingested_at >= ?"); params.append(since)
        where = " AND ".join(conditions) if conditions else "1=1"
        rows = self.conn.execute(
            f"SELECT * FROM business_entities WHERE {where} ORDER BY ingested_at DESC LIMIT ?",
            params + [limit]
        ).fetchall()
        return [self._parse_json_fields(dict(r), ["properties"]) for r in rows]

    def db_insert_business_insight(self, insight_id, category, title, description, severity, confidence, related_entities, evidence_chain):
        if not self.conn:
            return
        self.conn.execute(
            """INSERT OR REPLACE INTO business_insights
               (insight_id, category, title, description, severity, confidence, related_entities, evidence_chain)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (insight_id, category, title, description, severity, confidence,
             json.dumps(related_entities), json.dumps(evidence_chain))
        )
        self.conn.commit()

    def db_get_business_insights(self, category=None, limit=50):
        if not self.conn:
            return []
        if category:
            rows = self.conn.execute(
                "SELECT * FROM business_insights WHERE category = ? ORDER BY generated_at DESC LIMIT ?",
                (category, limit)
            ).fetchall()
        else:
            rows = self.conn.execute(f"SELECT * FROM business_insights ORDER BY generated_at DESC LIMIT ?", (limit,)).fetchall()
        return [self._parse_json_fields(dict(r), ["related_entities", "evidence_chain"]) for r in rows]

    # ── Security event methods ──

    def db_insert_security_event(self, event_id, attack_type, severity, title, description="",
                                  source_agent_id=None, target_agent_ids="[]", affected_memory_ids="[]",
                                  affected_tool_names="[]", indicators="[]", raw_evidence="{}", risk_score=0.0):
        if not self.conn:
            return
        self.conn.execute(
            """INSERT OR REPLACE INTO security_events
               (event_id, attack_type, severity, title, description, source_agent_id,
                target_agent_ids, affected_memory_ids, affected_tool_names,
                indicators, raw_evidence, risk_score)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (event_id, attack_type, severity, title, description, source_agent_id,
             target_agent_ids, affected_memory_ids, affected_tool_names,
             indicators, raw_evidence, risk_score)
        )
        self.conn.commit()

    def db_get_security_events(self, event_id=None, attack_type=None, severity=None, limit=100):
        if not self.conn:
            return []
        conditions, params = [], []
        if event_id:
            conditions.append("event_id = ?"); params.append(event_id)
        if attack_type:
            conditions.append("attack_type = ?"); params.append(attack_type)
        if severity:
            conditions.append("severity = ?"); params.append(severity)
        where = " AND ".join(conditions) if conditions else "1=1"
        rows = self.conn.execute(
            f"SELECT * FROM security_events WHERE {where} ORDER BY detected_at DESC LIMIT ?",
            params + [limit]
        ).fetchall()
        return [self._parse_json_fields(dict(r), ["target_agent_ids", "affected_memory_ids", "affected_tool_names",
                                                    "indicators", "raw_evidence", "propagation_path"]) for r in rows]

    def db_mitigate_security_event(self, event_id, action):
        if not self.conn:
            return
        self.conn.execute(
            "UPDATE security_events SET mitigated = 1, mitigation_action = ? WHERE event_id = ?",
            (action, event_id)
        )
        self.conn.commit()

    # ── Prediction methods ──

    def db_insert_prediction(self, prediction_id, category, title, description, probability, impact_score, risk_score, time_horizon, related_entities, signals, recommended_action):
        if not self.conn:
            return
        self.conn.execute(
            """INSERT OR REPLACE INTO predictions
               (prediction_id, category, title, description, probability, impact_score, risk_score, time_horizon, related_entities, signals, recommended_action)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (prediction_id, category, title, description, probability, impact_score, risk_score, time_horizon,
             json.dumps(related_entities), json.dumps(signals), recommended_action)
        )
        self.conn.commit()

    def db_get_predictions(self, category=None, limit=50):
        if not self.conn:
            return []
        if category:
            rows = self.conn.execute(
                "SELECT * FROM predictions WHERE category = ? ORDER BY generated_at DESC LIMIT ?",
                (category, limit)
            ).fetchall()
        else:
            rows = self.conn.execute(f"SELECT * FROM predictions ORDER BY generated_at DESC LIMIT ?", (limit,)).fetchall()
        return [self._parse_json_fields(dict(r), ["related_entities", "signals"]) for r in rows]

    # ── TTL / cleanup ──

    def _delete_old_events(self, retention_days=90):
        if not self.conn:
            return
        cutoff = (datetime.utcnow() - timedelta(days=retention_days)).isoformat()
        for tbl in ["agent_events", "agent_metrics", "security_alerts", "security_events"]:
            self.conn.execute(f"DELETE FROM {tbl} WHERE timestamp < ? OR detected_at < ?", (cutoff, cutoff))
        self.conn.commit()

    def purge_old_events(self, retention_days=90):
        self._delete_old_events(retention_days)

    def close(self):
        if self.conn:
            self._delete_old_events()
            self.conn.close()
            self.conn = None
            self._connected = False
            logger.info("sqlite analytics disconnected")

    @staticmethod
    def _parse_json_fields(row: dict, fields: list[str]) -> dict:
        for f in fields:
            if f in row and isinstance(row[f], str):
                try:
                    row[f] = json.loads(row[f])
                except (json.JSONDecodeError, TypeError):
                    pass
        return row


analytics = SQLiteAnalytics()
