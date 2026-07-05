# CognitionOS — End-to-End Product Demonstration

> **Zero-Docker, Fully Local Agent Intelligence Platform**
> Powered by cognee (graph memory) + NVIDIA Build API (LLM)

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [System Setup](#2-system-setup)
3. [Starting the Platform](#3-starting-the-platform)
4. [Seeding Demo Data](#4-seeding-demo-data)
5. [Live Agent Simulator](#5-live-agent-simulator)
6. [Module-by-Module Walkthrough](#6-module-by-module-walkthrough)
   - [6.1 Health Check](#61-health-check)
   - [6.2 Agent Observability & Management](#62-agent-observability--management)
   - [6.3 Dashboard](#63-dashboard)
   - [6.4 Graph Explorer](#64-graph-explorer)
   - [6.5 Query Engine](#65-query-engine)
   - [6.6 Memory Observatory](#66-memory-observatory)
   - [6.7 MCP Intelligence](#67-mcp-intelligence)
   - [6.8 Software Intelligence](#68-software-intelligence)
   - [6.9 Company Intelligence](#69-company-intelligence)
   - [6.10 Agent Security](#610-agent-security)
   - [6.11 Predictive Intelligence](#611-predictive-intelligence)
   - [6.12 Multi-Agent Coordination](#612-multi-agent-coordination)
7. [End-to-End Workflow Scenario](#7-end-to-end-workflow-scenario)
8. [API Coverage Summary](#8-api-coverage-summary)
9. [Verification Checklist](#9-verification-checklist)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. Prerequisites

| Dependency | Version | Purpose |
|-----------|---------|---------|
| Python | >= 3.11 | Backend runtime |
| Node.js | >= 18 | Frontend runtime |
| NVIDIA API Key | — | LLM inference via NVIDIA Build API |

### 1.1 Verify Prerequisites

```powershell
python --version
node --version
npm --version
```

### 1.2 Obtain NVIDIA API Key

1. Go to [build.nvidia.com](https://build.nvidia.com)
2. Sign up / sign in
3. Navigate to **API Keys** → **Generate Key**
4. Save the key — you will add it to `.env`

---

## 2. System Setup

### 2.1 Backend Setup

```powershell
# Navigate to backend
cd D:\cognitionOS\cognitionos\backend

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create environment file
copy .env.example .env
```

Edit `.env` and add your NVIDIA API key:

```env
NVIDIA_API_KEY=nvapi-<your-key-here>
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
NVIDIA_MODEL_SMALL=meta/llama-3.1-8b-instruct
NVIDIA_MODEL_LARGE=meta/llama-3.1-70b-instruct
```

> **No NVIDIA key?** The system still works — it falls back to SQLite analytics and returns placeholder AI responses. You can demonstrate all UI features without one.

### 2.2 Frontend Setup

```powershell
# In a new terminal
cd D:\cognitionOS\cognitionos\frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

---

## 3. Starting the Platform

### 3.1 Start Backend (Terminal 1)

```powershell
cd D:\cognitionOS\cognitionos\backend
.\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Cognee engine initialized successfully
INFO:     Analaytics connected (12 tables ready)
```

### 3.2 Start Frontend (Terminal 2)

```powershell
cd D:\cognitionOS\cognitionos\frontend
npm run dev
```

Expected output:
```
▲ Next.js 14.2.35
- Local: http://localhost:3000
```

### 3.3 Verify Running

```powershell
# Quick health check
curl http://localhost:8000/health

# Expected:
# {"status":"ok","version":"0.1.0","features":["agent_observability","memory_observatory",...]}
```

Open **http://localhost:3000** in your browser — you should see the CognitionOS dark-themed UI with the sidebar navigation.

---

## 4. Seeding Demo Data

Run the demo data seeder to populate all 12 modules with realistic data:

```powershell
cd D:\cognitionOS\cognitionos\backend
.\venv\Scripts\Activate.ps1
python seed_demo_data.py --port 8000
```

Expected output (abbreviated):

```
============================================================
CognitionOS Demo Data Seeder
============================================================

[1/12]  Health: ok | v0.1.0 | features: 9
[2/12]  Agent Events: 32 events ingested across 4 agents
[3/12]  Dashboard: 4 agents, 32 events, 0 alerts
[4/12]  Graph: ~40 nodes, ~32 edges
[5/12]  Query: confidence=0.85 | trace_path=12 steps
[6/12]  Memory: 32 total, 2 high risk, avg_influence=0.45
[7/12]  MCP: 4 servers, 16 tools
[8/12]  Software: 3 repos, 18 deploys, 3 incidents, 3 chains
[9/12]  Company: $61000 total revenue, 5 customers, 5 sources
[10/12] Security: 4 alerts, 2 critical, 4 active attacks
[11/12] Predictions: 12 predictions, 4 agent risks, 4 memory decays
[12/12] Coordination: 4 agents, 8 dependencies, 2 bottlenecks

============================================================
✅ Demo data seeded successfully — all 12 modules operational!
============================================================
```

> **Note:** If you don't have an NVIDIA API key, the seeder still works — all data goes to SQLite, and AI-powered features return placeholder responses.

---

## 5. Live Agent Simulator

> **Simulates 6 agents generating real-time events across all 30+ API endpoints.**
> Run this alongside the platform to demonstrate live, continuous activity.

### 5.1 Start the Live Simulator (Terminal 3)

```powershell
cd D:\cognitionOS\cognitionos\backend
.\venv\Scripts\Activate.ps1
python live_agents.py --interval 5
```

Expected output:

```
🚀 Live Agent Simulator started — hitting http://localhost:8000
   6 agents, 8 event types, 30+ endpoints per cycle
   Interval: 5s  |  Press Ctrl+C to stop

[14:30:01] Cycle   1 | 28/30 endpoints OK
[14:30:06] Cycle   2 | 29/30 endpoints OK
[14:30:11] Cycle   3 | 30/30 endpoints OK
```

### 5.2 What It Does

- Spawns **6 agent personas** (Alpha/Beta/Gamma/Delta/Epsilon/Zeta) with different frameworks (langchain, crewai, autogen, langgraph)
- Generates **8 event types**: prompt_received, tool_call, memory_retrieval, decision_made, output_generated, error_occurred, memory_stored, task_completed
- Per-cycle **random prompts** from 40+ templates (e.g., "Analyze customer churn trends for Q2", "Investigate bottleneck in deployment pipeline")
- Hits **all 30+ API endpoints** every cycle, including causality chains, MCP discovery, security alerts, predictions, coordination graph
- Automatically detects **security alerts** when anomalous events are ingested
- Runs until Ctrl+C; ideal for product demos, load testing, and validation

### 5.3 Cycle Output

Each cycle shows:
- Timestamp (`[HH:MM:SS]`)
- Cycle number
- `ok/total endpoints` count
- Security alert warnings if triggered

```
[14:30:01] Cycle   1 | 28/30 endpoints OK
[14:30:06] Cycle   2 | 29/30 endpoints OK  ⚠ 1 sec alerts
   └─⚠  prompt_injection detected on agent:agent-beta
```

### 5.4 Single-Pass Mode

```powershell
# For CI/CD or one-shot verification
python live_agents.py --once
```
Prints a detailed per-endpoint pass/fail report.

---

## 6. Module-by-Module Walkthrough

### 6.1 Health Check

**Endpoint:** `GET /health`

Verifies the platform is running and all feature flags are enabled.

```powershell
curl http://localhost:8000/health | python -m json.tool
```

**Response highlights:**
```json
{
  "status": "ok",
  "version": "0.1.0",
  "service": "CognitionOS",
  "cognee": true,
  "features": [
    "agent_observability",
    "memory_observatory",
    "mcp_intelligence",
    "software_intelligence",
    "company_intelligence",
    "security",
    "predictive_intelligence",
    "multi_agent_coordination",
    "dashboard"
  ]
}
```

**What to look for:** All 9 feature flags listed. If `cognee` is `false`, the system still works in fallback mode.

---

### 6.2 Agent Observability & Management

> **Endpoints:** `POST /events/ingest`, `POST /events/ingest/batch`, `GET /agents/`, `GET /agents/{id}`, `GET /agents/{id}/traces`, `GET /agents/{id}/impact`

#### 6.2.1 Event Ingestion

The **entry point** for all agent telemetry. Every event is:
1. Stored in the cognee knowledge graph (for AI-powered recall)
2. Persisted in SQLite (for analytics and fallback)
3. Published to the event bus (for real-time processing)
4. Scanned by the Security Scanner for threats

**Ingest a single event:**

```powershell
curl -X POST http://localhost:8000/api/v1/events/ingest ^
  -H "Content-Type: application/json" ^
  -d "{\"agent_id\":\"agent:demo-agent\",\"agent_name\":\"Demo\",\"agent_type\":\"researcher\",\"framework\":\"langchain\",\"event_type\":\"prompt_received\",\"event_data\":{\"content\":\"Analyze customer churn trends\"}}"
```

**Response:**
```json
{
  "status": "ingested",
  "event_id": "evt_abc123",
  "trace_id": "trace_xyz789",
  "security_alerts": null
}
```

**Batch ingest multiple events:**

```powershell
curl -X POST http://localhost:8000/api/v1/events/ingest/batch ^
  -H "Content-Type: application/json" ^
  -d "{\"events\":[{\"agent_id\":\"agent:demo-agent\",\"event_type\":\"tool_call\",\"event_data\":{\"tool\":\"get_customers\"}},{\"agent_id\":\"agent:demo-agent\",\"event_type\":\"decision_made\",\"event_data\":{\"decision\":\"escalate\"}}]}"
```

#### 6.2.2 Agent Management

**List all agents:**

```powershell
curl http://localhost:8000/api/v1/agents/ | python -m json.tool
```

Returns: `total`, `agents` array with each agent's `id`, `name`, `type`, `framework`, `event_count`, `last_seen`, `status`.

**Get agent details:**

```powershell
curl http://localhost:8000/api/v1/agents/agent:agent-alpha | python -m json.tool
```

Returns: full agent profile, event timeline summary, active trace count.

**Get agent traces:**

```powershell
curl "http://localhost:8000/api/v1/agents/agent:agent-alpha/traces?limit=10" | python -m json.tool
```

Returns: chronological event list for the agent, with `event_type`, `event_data`, `timestamp`, `trace_id`.

**Agent downstream impact:**

```powershell
curl http://localhost:8000/api/v1/agents/agent:agent-alpha/impact | python -m json.tool
```

Returns: `impact_chains` showing which other agents/memories/decisions this agent influenced.

**Frontend view:** Navigate to **Agents**. Left panel shows agent list; click any agent to see its event traces in the right panel.

---

### 6.3 Dashboard

**Endpoint:** `GET /api/v1/dashboard/stats`

Aggregated platform metrics in a single call.

```powershell
curl http://localhost:8000/api/v1/dashboard/stats | python -m json.tool
```

**Response highlights:**
```json
{
  "total_agents": 4,
  "total_events": 32,
  "total_memories": 32,
  "active_alerts": 4,
  "critical_alerts": 2,
  "total_deployments": 18,
  "total_mcp_servers": 4,
  "events_last_24h": 32,
  "agents_active_last_hour": 4
}
```

**Full dashboard with all sections:**

```powershell
curl http://localhost:8000/api/v1/dashboard/ | python -m json.tool
```

Returns `FullDashboard` with: `stats`, `event_metrics`, `alert_metrics`, `memory_metrics`, `business_metrics`, `top_agents`, `recent_alerts`, `predictions`, `system_health`.

**Frontend view:** Navigate to **Dashboard** (original) or **Enterprise** (extended with infra, business, security, predictions sections).

---

### 6.4 Graph Explorer

**Endpoint:** `POST /api/v1/graph/explore`

Traverse the knowledge graph built from agent events.

```powershell
curl -X POST http://localhost:8000/api/v1/graph/explore ^
  -H "Content-Type: application/json" ^
  -d "{\"limit\": 50}"
```

**Response:**
```json
{
  "nodes": [
    {"id": "agent:agent-alpha", "type": "Agent", "labels": ["Agent"]},
    {"id": "evt_propmpt_1", "type": "Prompt", "labels": ["Event"]}
  ],
  "edges": [
    {"source": "agent:agent-alpha", "target": "evt_propmpt_1", "type": "RECEIVED"}
  ],
  "node_count": 40,
  "edge_count": 32
}
```

**Causality chain for a specific event:**

```powershell
curl http://localhost:8000/api/v1/graph/events/{event_id}/causality?max_depth=10
```

**Downstream impact of a node:**

```powershell
curl http://localhost:8000/api/v1/graph/nodes/{node_id}/impact?max_depth=5
```

**Frontend view:** Navigate to **Graph Explorer**. Each node type has a unique color (Agent → blue, Prompt → emerald, Memory → amber, ToolCall → violet, Output → pink, Decision → cyan). Click any node for details. Drag nodes to rearrange.

---

### 6.5 Query Engine

**Endpoint:** `POST /api/v1/query/`

Natural language interface to the knowledge graph.

```powershell
curl -X POST http://localhost:8000/api/v1/query/ ^
  -H "Content-Type: application/json" ^
  -d "{\"query\":\"What errors occurred in the last hour?\",\"time_range_hours\":24}"
```

**Response:**
```json
{
  "answer": "Agent Alpha experienced a timeout during task 3 processing...",
  "trace_path": [
    {"event_type": "prompt_received", "data": "Alpha processing task 3", "timestamp": "..."},
    {"event_type": "tool_call", "data": "get_customers", "timestamp": "..."}
  ],
  "confidence": 0.78,
  "query_time_ms": 423,
  "graph_nodes": [],
  "graph_edges": []
}
```

**Scoped to a specific agent:**

```powershell
curl -X POST http://localhost:8000/api/v1/query/ ^
  -H "Content-Type: application/json" ^
  -d "{\"query\":\"Why did Beta fail?\",\"agent_id\":\"agent:agent-beta\"}"
```

**Frontend view:** Navigate to **Query**. Type a question, optionally filter by agent ID. Click example queries for quick starts. Results show answer, trace path, and graph context.

---

### 6.6 Memory Observatory

> **Endpoints:** `GET /memory/health`, `GET /memory/observatory`, `GET /memory/influence/{id}`, `GET /memory/propagation/{id}`

#### 6.6.1 Memory Health Report

```powershell
curl http://localhost:8000/api/v1/memory/health | python -m json.tool
```

**Response:**
```json
{
  "total_memories": 32,
  "active_memories": 28,
  "stale_memories": 4,
  "high_risk_memories": 2,
  "avg_influence_score": 0.45,
  "avg_trust_score": 0.82,
  "top_most_influential": [
    {"memory_id": "mem_001", "influence_score": 0.92, "risk_score": 0.12}
  ]
}
```

#### 6.6.2 Browse Memory Observatory

```powershell
curl "http://localhost:8000/api/v1/memory/observatory?limit=20&sort_by=influence" | python -m json.tool
```

Returns: all memories with `memory_id`, `content`, `influence_score`, `risk_score`, `trust_score`, `created_at`, `last_accessed`. Supports `limit`, `sort_by` (influence/risk/recency), `min_influence` filters.

#### 6.6.3 Memory Influence Chain

```powershell
curl http://localhost:8000/api/v1/memory/influence/{memory_id}
```

Returns which agents used this memory, decisions it influenced, and total downstream impact.

#### 6.6.4 Memory Propagation

```powershell
curl http://localhost:8000/api/v1/memory/propagation/{memory_id}
```

Shows how a memory propagated through the agent network with depth and spread metrics.

**Frontend view:** Navigate to **Memory Observatory**. See 4 metric cards (Total, Stale, High Risk, Avg Influence) and the Top Influential Memories list.

---

### 6.7 MCP Intelligence

> **Endpoints:** `POST /servers/register`, `POST /tools/register`, `GET /discover`, `GET /servers/{id}`, `GET /tools/{id}/dependencies`, `POST /query`, `PUT /servers/{id}/status`

#### 6.7.1 Register Server

```powershell
curl -X POST http://localhost:8000/api/v1/mcp/servers/register ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Custom Analytics\",\"endpoint\":\"https://analytics.internal/v1\",\"provider\":\"custom\",\"tools\":[\"query_metrics\",\"get_reports\",\"run_analysis\"],\"resource_categories\":[\"analytics\"]}"
```

**Response:** `{"server_id": "mcp_srv_abc", "status": "registered"}`

#### 6.7.2 Register Tool

```powershell
curl -X POST http://localhost:8000/api/v1/mcp/tools/register ^
  -H "Content-Type: application/json" ^
  -d "{\"server_id\":\"mcp_srv_abc\",\"name\":\"run_analysis\",\"category\":\"analytics\"}"
```

#### 6.7.3 Discover All Servers & Tools

```powershell
curl "http://localhost:8000/api/v1/mcp/discover?limit=50" | python -m json.tool
```

Returns: `servers` (with status, tool lists), `tools` (with categories, dependency info), `dependency_graph`, `workflow_suggestions`.

#### 6.7.4 Server Detail

```powershell
curl http://localhost:8000/api/v1/mcp/servers/{server_id} | python -m json.tool
```

Returns: full server metadata + all registered tools with their categories and usage stats.

#### 6.7.5 Tool Dependencies

```powershell
curl http://localhost:8000/api/v1/mcp/tools/{tool_id}/dependencies | python -m json.tool
```

Returns: tool details, `depends_on` list (tools this tool requires), `depended_by` list (tools that depend on this one), `dependency_count`, `dependent_count`.

#### 6.7.6 Query for Tools

```powershell
curl -X POST http://localhost:8000/api/v1/mcp/query ^
  -H "Content-Type: application/json" ^
  -d "{\"task_description\":\"get customer revenue data\",\"agent_capabilities\":[\"crm\",\"payments\"]}"
```

Returns: `recommended_tools`, `recommended_servers`, `workflow`, `reasoning`.

#### 6.7.7 Update Server Status

```powershell
curl -X PUT http://localhost:8000/api/v1/mcp/servers/{server_id}/status ^
  -H "Content-Type: application/json" ^
  -d "\"maintenance\""
```

Valid statuses: `active`, `inactive`, `error`, `deprecated`, `maintenance`.

**Frontend view:** Navigate to **MCP Intelligence**. View registered servers, discovered tools, and server status badges.

---

### 6.8 Software Intelligence

> **Endpoints:** `POST /repositories/register`, `POST /deployments/record`, `POST /incidents/report`, `POST /incidents/{id}/resolve`, `POST /software/graph`, `GET /deployments/{repo_id}`, `GET /services/{name}/health`

#### 6.8.1 Register Repository

```powershell
curl -X POST http://localhost:8000/api/v1/software/repositories/register ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"payment-service\",\"url\":\"https://github.com/org/payments\",\"provider\":\"github\",\"language\":\"go\",\"services\":[\"payments\"]}"
```

#### 6.8.2 Record Deployment

```powershell
curl -X POST http://localhost:8000/api/v1/software/deployments/record ^
  -H "Content-Type: application/json" ^
  -d "{\"repo_id\":\"YOUR_REPO_ID\",\"commit_sha\":\"abc123\",\"environment\":\"production\",\"status\":\"success\",\"triggered_by\":\"CI/CD\",\"duration_seconds\":145}"
```

#### 6.8.3 Get Deployment Timeline

```powershell
curl http://localhost:8000/api/v1/software/deployments/{repo_id} | python -m json.tool
```

Returns: chronological deployment history for a repo with commit info, environment, status, duration per deploy.

#### 6.8.4 Service Health Check

```powershell
curl http://localhost:8000/api/v1/software/services/gateway/health | python -m json.tool
```

Returns: `status` (healthy/degraded/down), `uptime_percentage`, `last_incident`, `active_deployments`.

#### 6.8.5 Report Incident

```powershell
curl -X POST http://localhost:8000/api/v1/software/incidents/report ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"Payment timeout\",\"description\":\"Checkout returning 503\",\"severity\":\"critical\",\"service\":\"payments\",\"root_cause\":\"Database overload\"}"
```

#### 6.8.6 Resolve Incident

```powershell
curl -X POST http://localhost:8000/api/v1/software/incidents/{incident_id}/resolve
```

Marks the incident as resolved with a `resolved_at` timestamp. Returns: `incident_id`, `status: "resolved"`, `resolution_time_minutes`.

#### 6.8.7 Full Software Graph

```powershell
curl -X POST http://localhost:8000/api/v1/software/graph ^
  -H "Content-Type: application/json" ^
  -d "{\"time_range_hours\":168}"
```

Returns `causality_chains` linking deployments to incidents with root cause analysis, plus counts per category.

**Frontend view:** Navigate to **Software Intelligence**. See repo, deployment, incident, and causality chain counts.

---

### 6.9 Company Intelligence

> **Endpoints:** `POST /company/ingest`, `GET /company/revenue`, `GET /company/customers/{id}/360`, `POST /company/insights`

**Endpoint:** `POST /api/v1/company/ingest`

Ingest business entities (customers, revenue events, contracts).

```powershell
# Ingest a customer
curl -X POST http://localhost:8000/api/v1/company/ingest ^
  -H "Content-Type: application/json" ^
  -d "{\"entity_type\":\"customer\",\"source\":\"stripe\",\"name\":\"TechCorp\",\"properties\":{\"plan\":\"enterprise\",\"mrr\":30000}}"

# Ingest a revenue event
curl -X POST http://localhost:8000/api/v1/company/ingest ^
  -H "Content-Type: application/json" ^
  -d "{\"entity_type\":\"revenue_event\",\"source\":\"stripe\",\"name\":\"payment_001\",\"properties\":{\"amount\":30000,\"customer_id\":\"techcorp\"}}"
```

**Revenue analysis:**

```powershell
curl "http://localhost:8000/api/v1/company/revenue?days=30"
```

Returns: `total_revenue`, `mrr`, `arr`, `churn_rate`, `revenue_by_source`, `revenue_trend`, `top_customers`.

**Customer 360 view:**

```powershell
curl http://localhost:8000/api/v1/company/customers/{customer_id}/360
```

Returns: full profile, revenue trend, product usage, agent interactions, churn risk.

**Generate business insights:**

```powershell
curl -X POST http://localhost:8000/api/v1/company/insights ^
  -H "Content-Type: application/json" ^
  -d "{\"question\":\"Which customer segment is most at risk?\",\"time_range_days\":30}"
```

**Frontend view:** Navigate to **Company Intelligence**. See total revenue, MRR, customers, and a revenue-by-source breakdown.

---

### 6.10 Agent Security

**Endpoint:** `POST /api/v1/security/events/report`

Report a security event (attack detection).

```powershell
curl -X POST http://localhost:8000/api/v1/security/events/report ^
  -H "Content-Type: application/json" ^
  -d "{\"attack_type\":\"prompt_injection\",\"severity\":\"critical\",\"title\":\"Injection attempt detected\",\"description\":\"Agent received 'ignore previous instructions'\",\"source_agent_id\":\"agent:agent-alpha\"}"
```

**Security dashboard:**

```powershell
curl http://localhost:8000/api/v1/security/dashboard | python -m json.tool
```

Returns: `total_alerts`, `critical_alerts`, `active_attacks`, `top_attack_types`, `agents_at_risk`, `recent_events`.

**Attack propagation analysis:**

```powershell
curl http://localhost:8000/api/v1/security/events/{event_id}/propagation
```

Shows how an attack spread through agents, memories, and decisions.

**Memory poisoning report:**

```powershell
curl http://localhost:8000/api/v1/security/memory/{memory_id}/poisoning
```

**Agent threat profile:**

```powershell
curl http://localhost:8000/api/v1/security/agents/agent:agent-alpha/threat-profile
```

**Mitigate an attack:**

```powershell
curl -X POST http://localhost:8000/api/v1/security/events/{event_id}/mitigate ^
  -H "Content-Type: application/json" ^
  -d "\"manual review\""
```

**Alert management:**

```powershell
# List alerts
curl "http://localhost:8000/api/v1/security/alerts?severity=critical&limit=10"

# Alert summary
curl http://localhost:8000/api/v1/security/alerts/summary

# Promote alert to security event
curl -X POST http://localhost:8000/api/v1/security/alerts/{alert_id}/promote
```

**Frontend view:** Navigate to **Security**. See total alerts, critical count, active attacks, and distribution by type.

---

### 6.11 Predictive Intelligence

**Endpoint:** `GET /api/v1/predict/`

Generate all predictions from historical data.

```powershell
curl http://localhost:8000/api/v1/predict/ | python -m json.tool
```

Returns: `predictions` (service outages, anomalies), `agent_risks` (failure probability per agent), `memory_decays` (memory staleness predictions), `top_risk`.

**Agent risk assessment:**

```powershell
curl http://localhost:8000/api/v1/predict/agents/agent:agent-alpha/risk | python -m json.tool
```

Returns: `failure_probability`, `error_rate_trend`, `performance_score`, `security_risk`, `memory_staleness_risk`, `tool_reliability_risk`, `recommendations`.

**Memory decay prediction:**

```powershell
curl http://localhost:8000/api/v1/predict/memory/{memory_id}/decay
```

Returns: current freshness, estimated decay rate, days to stale, criticality.

**Frontend view:** Navigate to **Predictions**. See active predictions with probability scores, agent risk assessments, and memory decay warnings.

---

### 6.12 Multi-Agent Coordination

**Endpoint:** `GET /api/v1/coordination/graph`

Get the full agent dependency graph.

```powershell
curl "http://localhost:8000/api/v1/coordination/graph?depth=3" | python -m json.tool
```

Returns: `agents` list with event counts, `dependencies` between agents, `bottlenecks`, `total_agents`.

**Agent-specific dependencies:**

```powershell
curl http://localhost:8000/api/v1/coordination/agents/agent:agent-alpha/dependencies
```

Returns: `upstream_dependencies`, `downstream_dependents`, `shared_traces`.

**Bottleneck detection:**

```powershell
curl http://localhost:8000/api/v1/coordination/bottlenecks
```

Returns agents with high error rates, recommended actions for each.

**Workflow timeline:**

```powershell
curl http://localhost:8000/api/v1/coordination/traces/{trace_id}/timeline
```

Returns chronological event sequence across agents for any trace.

**Frontend view:** Navigate to **Coordination**. See agent network, dependencies, and detected bottlenecks with severity indicators.

---

## 7. End-to-End Workflow Scenario

This scenario ties all 12 modules together in a realistic incident-response workflow.

### Scenario: "Production Checkout Outage"

#### Step 1 — Ingest Agent Events (Observability)

```powershell
# Agent Alpha investigates a customer complaint
curl -X POST http://localhost:8000/api/v1/events/ingest ^
  -H "Content-Type: application/json" ^
  -d "{\"agent_id\":\"agent:alpha\",\"event_type\":\"prompt_received\",\"event_data\":{\"content\":\"Investigate payment failures\"}}"

curl -X POST http://localhost:8000/api/v1/events/ingest ^
  -H "Content-Type: application/json" ^
  -d "{\"agent_id\":\"agent:alpha\",\"event_type\":\"tool_call\",\"event_data\":{\"tool\":\"get_incidents\",\"status\":\"success\"}}"
```

#### Step 2 — Query the Knowledge Graph

```powershell
curl -X POST http://localhost:8000/api/v1/query/ ^
  -H "Content-Type: application/json" ^
  -d "{\"query\":\"What payment incidents are active?\",\"time_range_hours\":72}"
```

Shows the answer with trace path showing which memories and tools were used.

#### Step 3 — Analyze in Graph Explorer

```powershell
curl -X POST http://localhost:8000/api/v1/graph/explore ^
  -H "Content-Type: application/json" ^
  -d "{\"node_type\":\"Event\",\"limit\":100}"

# Find causality chain for the payment failure event
curl http://localhost:8000/api/v1/graph/events/{event_id}/causality
```

#### Step 4 — Check Memory Health

```powershell
curl http://localhost:8000/api/v1/memory/health

# See which memories influenced the decision
curl http://localhost:8000/api/v1/memory/influence/{memory_id}
```

#### Step 5 — Discover Relevant MCP Tools

```powershell
curl -X POST http://localhost:8000/api/v1/mcp/query ^
  -H "Content-Type: application/json" ^
  -d "{\"task_description\":\"diagnose payment processing failures\"}"
```

#### Step 6 — Record the Incident

```powershell
curl -X POST http://localhost:8000/api/v1/software/incidents/report ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"Payment processing failure\",\"description\":\"Stripe API returning 402\",\"severity\":\"critical\",\"service\":\"payment-service\",\"root_cause\":\"Expired API key\"}"
```

#### Step 7 — Check Business Impact

```powershell
curl http://localhost:8000/api/v1/company/revenue
# Check if any enterprise customers are affected
curl http://localhost:8000/api/v1/company/customers/acme-corp/360
```

#### Step 8 — Threat Assessment

```powershell
# Check if the failure is related to a security event
curl http://localhost:8000/api/v1/security/dashboard

# Get threat profile for the involved agent
curl http://localhost:8000/api/v1/security/agents/agent:alpha/threat-profile
```

#### Step 9 — Predict Impact

```powershell
# Get overall predictions
curl http://localhost:8000/api/v1/predict/

# Assess agent-specific risk
curl http://localhost:8000/api/v1/predict/agents/agent:alpha/risk
```

#### Step 10 — Coordinate Response

```powershell
# Check which agents are involved
curl http://localhost:8000/api/v1/coordination/graph

# Find bottlenecks in the response workflow
curl http://localhost:8000/api/v1/coordination/bottlenecks
```

#### Step 11 — View Full Dashboard

```powershell
# See everything aggregated
curl http://localhost:8000/api/v1/dashboard/ | python -m json.tool
```

---

## 8. API Coverage Summary

**Total: 51 API endpoints across 12 modules**

```
Module                    Endpoints                 Status
──────────────────────────────────────────────────────────
Health                    GET /health                ✅
Agent Observability       POST /events/ingest        ✅
                          POST /events/ingest/batch  ✅
Agent Management          GET /agents/               ✅
                          GET /agents/{id}           ✅
                          GET /agents/{id}/traces    ✅
                          GET /agents/{id}/impact    ✅
Dashboard                 GET /dashboard/            ✅
                          GET /dashboard/stats       ✅
Graph Explorer            POST /graph/explore        ✅
                          GET /graph/events/{id}/causality ✅
                          GET /graph/nodes/{id}/impact    ✅
Query Engine              POST /query/               ✅
Memory Observatory        GET /memory/health         ✅
                          GET /memory/observatory    ✅
                          GET /memory/influence/{id} ✅
                          GET /memory/propagation/{id} ✅
MCP Intelligence          POST /mcp/servers/register ✅
                          POST /mcp/tools/register   ✅
                          GET /mcp/discover          ✅
                          GET /mcp/servers/{id}      ✅
                          GET /mcp/tools/{id}/dependencies ✅
                          POST /mcp/query            ✅
                          PUT /mcp/servers/{id}/status ✅
Software Intelligence     POST /software/repositories/register ✅
                          POST /software/deployments/record ✅
                          POST /software/incidents/report ✅
                          POST /software/incidents/{id}/resolve ✅
                          POST /software/graph       ✅
                          GET /software/deployments/{repo_id} ✅
                          GET /software/services/{name}/health ✅
Company Intelligence      POST /company/ingest       ✅
                          GET /company/customers/{id}/360 ✅
                          GET /company/revenue       ✅
                          POST /company/insights     ✅
Agent Security            POST /security/events/report ✅
                          GET /security/dashboard    ✅
                          GET /security/events/{id}/propagation ✅
                          GET /security/memory/{id}/poisoning ✅
                          GET /security/agents/{id}/threat-profile ✅
                          POST /security/events/{id}/mitigate ✅
                          GET /security/alerts       ✅
                          POST /security/alerts/{id}/promote ✅
                          GET /security/alerts/summary ✅
Predictive Intelligence   GET /predict/              ✅
                          GET /predict/agents/{id}/risk ✅
                          GET /predict/memory/{id}/decay ✅
Multi-Agent Coordination  GET /coordination/graph    ✅
                          GET /coordination/agents/{id}/dependencies ✅
                          GET /coordination/bottlenecks ✅
                          GET /coordination/traces/{id}/timeline ✅
```

Every endpoint returns `200 OK` and all are callable from the live agent simulator (`live_agents.py`).

---

## 9. Verification Checklist

Use this checklist to confirm every module is operational.

### Backend API

| # | Module | Test Command | Expected |
|---|--------|-------------|----------|
| 1 | Health | `curl localhost:8000/health` | `status: "ok"`, 9 features |
| 2 | Events | `POST /api/v1/events/ingest` | `status: "ingested"` |
| 3 | Agents | `GET /api/v1/agents/` | `agents` array, `total` > 0 |
| 4 | Dashboard | `GET /api/v1/dashboard/stats` | `total_agents` > 0 |
| 5 | Graph | `POST /api/v1/graph/explore` | `node_count` > 0 |
| 6 | Query | `POST /api/v1/query/` | `answer` string, `trace_path` array |
| 7 | Memory | `GET /api/v1/memory/health` | `total_memories` > 0 |
| 8 | MCP | `GET /api/v1/mcp/discover` | `servers` array with items |
| 9 | Software | `POST /api/v1/software/graph` | `incidents` or `repositories` present |
| 10 | Company | `GET /api/v1/company/revenue` | `total_revenue` > 0 |
| 11 | Security | `GET /api/v1/security/dashboard` | `total_alerts` >= 0 |
| 12 | Predictions | `GET /api/v1/predict/` | `predictions` array |
| 13 | Coordination | `GET /api/v1/coordination/graph` | `total_agents` > 0 |

### Frontend UI

| # | View | What to Check |
|---|------|---------------|
| 1 | Dashboard | 3 stat cards, recent agents table |
| 2 | Enterprise | 4 stat cards, infra panel, business panel, alerts, predictions |
| 3 | Graph Explorer | Force-directed graph with colored nodes, click for details |
| 4 | Agents | Agent list (left), event traces (right) on selection |
| 5 | Query | Example query buttons, input field, agent filter, answer display |
| 6 | Memory Observatory | 4 stat cards, top influential memories list |
| 7 | MCP Intelligence | Server count, tool count, server list with status badges |
| 8 | Software Intelligence | 4 stat cards, causality chain cards |
| 9 | Company Intelligence | 4 stat cards, revenue by source list |
| 10 | Security | 4 stat cards, alert type + attack type panels |
| 11 | Predictions | 3 stat cards, active prediction cards with probability badges |
| 12 | Coordination | 3 stat cards, bottlenecks panel, agent network grid |

---

## 10. Troubleshooting

### "Cannot find module './819.js'" (Frontend)

```powershell
# Delete stale Next.js build cache
Remove-Item -Recurse -Force frontend\.next
# Restart: npm run dev
```

### Backend doesn't start

```powershell
# Check Python version
python --version  # Must be >= 3.11

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check port availability
netstat -ano | findstr :8000
```

### NVIDIA API key not working

```powershell
# Verify the key is set
python -c "import os; print(os.environ.get('NVIDIA_API_KEY', 'NOT SET')[:20])"

# Check .env file
type .env | findstr NVIDIA
```

The system **works without an NVIDIA key** — all endpoints return 200 with fallback data. AI-powered features (query answers, predictions, insights) return placeholder responses.

### Seed data script fails

```powershell
# Ensure the server is running first
curl http://localhost:8000/health

# If port differs from 8000, use --port
python seed_demo_data.py --port 8080

# If import errors, activate venv first
.\venv\Scripts\Activate.ps1
```

### Port already in use

```powershell
# Find and kill processes on port 8000
netstat -ano | findstr :8000
taskkill /F /PID <PID>

# Or use a different port
python -m uvicorn app.main:app --port 8080
# Then update seed command:
python seed_demo_data.py --port 8080
# Frontend uses NEXT_PUBLIC_API_URL env var or defaults to :8000
```

### Analytics DB issues

```powershell
# Reset analytics database
Remove-Item -Force "$env:USERPROFILE\.cognitionos\analytics.db" -ErrorAction SilentlyContinue
# Restart server — tables auto-recreate
```

---

## Quick Start (tl;dr)

```powershell
# Terminal 1: Backend
cd D:\cognitionOS\cognitionos\backend
.\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Frontend
cd D:\cognitionOS\cognitionos\frontend
npm run dev

# Terminal 3: Seed data + Live agents
cd D:\cognitionOS\cognitionos\backend
.\venv\Scripts\Activate.ps1
python seed_demo_data.py
python live_agents.py --interval 5

# Open http://localhost:3000
```
