# CognitionOS — Run Guide

## Prerequisites

| Requirement | Version | Check |
|-------------|---------|-------|
| Docker | 24+ | `docker --version` |
| Docker Compose | 2.20+ | `docker compose version` |
| Python | 3.10–3.14 | `python --version` |
| Node.js | 18+ | `node --version` |
| OpenAI API Key | — | Must have access to `gpt-4o-mini` |

## Environment

Create `.env` in `backend/`:

```env
OPENAI_API_KEY=sk-your-key-here
LOG_LEVEL=INFO
```

Or set as environment variable — the API container reads `OPENAI_API_KEY`
from the host environment via `${OPENAI_API_KEY:-}` in docker-compose.yml.

## 1. Development (Local, No Docker)

### 1a. Backend

```bash
cd cognitionos\backend

# Create virtual environment
python -m venv venv
venv\Scripts\Activate

# Install dependencies (setuptools downgrade needed for pkg_resources)
pip install setuptools==75.8.2
pip install -r requirements.txt

# The dependencies below require a running Docker infrastructure.
# Alternatively run them directly if you have local installs.

# Start backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will start and attempt to connect to Neo4j, Redis, and ClickHouse.
It will serve requests even if those services are down (with reduced
functionality via fallback paths).

### 1b. Frontend

```bash
cd cognitionos\frontend

npm install
npm run dev
# → http://localhost:3000
```

### 1c. SDK (for instrumenting agents)

```bash
cd cognitionos\sdk
pip install -e .
```

Then in your agent code:

```python
from cognitionos import CognitionOSClient, AgentTracer

client = CognitionOSClient(api_url="http://localhost:8000")
tracer = AgentTracer(client, agent_id="my-agent", agent_name="My Agent")

with tracer.trace_prompt("Help customer"):
    with tracer.trace_tool_call("get_data", {"id": 1}):
        result = get_data(1)
    with tracer.trace_decision("Do X", "Because Y"):
        pass
```

## 2. Production (Docker Compose)

### 2a. Start all services

```bash
cd cognitionos

# Set your OpenAI key (required for cognee LLM features)
set OPENAI_API_KEY=sk-your-key-here

# Build and start
docker compose up -d --build

# Check all services are healthy
docker compose ps
```

Expected healthy services after ~30 seconds:

| Service | Port | Health check |
|---------|------|-------------|
| neo4j | 7474 (HTTP), 7687 (Bolt) | cypher-shell RETURN 1 |
| zookeeper | 2181 | nc port check |
| kafka | 9092 | nc port check |
| redis | 6379 | redis-cli ping |
| clickhouse | 8123 (HTTP), 9000 (Native) | /ping endpoint |
| api | 8000 | /health endpoint |
| frontend | 3000 | Next.js |

### 2b. Verify the API is running

```bash
curl http://localhost:8000/health
# → {"status":"ok","version":"0.1.0","service":"CognitionOS","cognee":true}
```

If `cognee` is `false`, check that `OPENAI_API_KEY` is set and cognee
initialized correctly. The API will still work in fallback mode.

### 2c. Seed demo data

```bash
# Windows:
.\scripts\seed-data.ps1

# Or curl directly:
curl -X POST http://localhost:8000/api/v1/events/ingest/batch ^
  -H "Content-Type: application/json" ^
  -d @scripts\seed-data.json
```

If the `.ps1` script doesn't exist yet, create `scripts\seed-data.json`:

```json
{
  "events": [
    {
      "agent_id": "demo-support-agent",
      "agent_name": "Customer Support Agent",
      "agent_type": "support",
      "framework": "langgraph",
      "event_type": "prompt",
      "event_data": {"prompt": "Help customer with refund request for order ORD-12345", "tokens": 45},
      "metadata": {"customer_id": "CUST-001", "priority": "high"}
    },
    {
      "agent_id": "demo-support-agent",
      "agent_name": "Customer Support Agent",
      "agent_type": "support",
      "framework": "langgraph",
      "event_type": "memory_retrieval",
      "event_data": {"memory_id": "mem-001", "content": "Customer order history: 3 previous purchases, 1 refund. Customer is on Premium plan."},
      "metadata": {"relevance_score": 0.92}
    },
    {
      "agent_id": "demo-support-agent",
      "agent_name": "Customer Support Agent",
      "agent_type": "support",
      "framework": "langgraph",
      "event_type": "tool_call",
      "event_data": {"tool_name": "get_order_details", "input": {"order_id": "ORD-12345"}, "output": {"status": "delivered", "amount": 49.99}},
      "metadata": {"duration_ms": 230}
    },
    {
      "agent_id": "demo-support-agent",
      "agent_name": "Customer Support Agent",
      "agent_type": "support",
      "framework": "langgraph",
      "event_type": "decision",
      "event_data": {"decision": "Approve full refund of $49.99", "reasoning": "Customer meets refund criteria within 30-day policy. Premium customer."},
      "metadata": {"confidence": 0.95}
    },
    {
      "agent_id": "demo-support-agent",
      "agent_name": "Customer Support Agent",
      "agent_type": "support",
      "framework": "langgraph",
      "event_type": "output",
      "event_data": {"output": "Your refund of $49.99 has been approved and will be processed within 3-5 business days."},
      "metadata": {"customer_satisfaction": "positive"}
    },
    {
      "agent_id": "demo-coding-agent",
      "agent_name": "Code Review Agent",
      "agent_type": "engineering",
      "framework": "crewai",
      "event_type": "tool_call",
      "event_data": {"tool_name": "github_pr_review", "input": {"repo": "cognitionos/demo", "pr": "42"}, "output": {"comments": 3, "approved": true}},
      "metadata": {"duration_ms": 1500}
    },
    {
      "agent_id": "demo-coding-agent",
      "agent_name": "Code Review Agent",
      "agent_type": "engineering",
      "framework": "crewai",
      "event_type": "error",
      "event_data": {"error": "GitHub API rate limit exceeded after 2 retries", "retry_count": 2, "suggested_action": "Wait 60 seconds before retrying"},
      "metadata": {"severity": "warning", "impact": "delayed"}
    },
    {
      "agent_id": "demo-research-agent",
      "agent_name": "Market Research Agent",
      "agent_type": "research",
      "framework": "autogen",
      "event_type": "memory_storage",
      "event_data": {"memory_id": "mem-002", "content": "Competitor X launched new AI feature causing 23% market segment growth. Key insight: first-mover advantage in agentic workflows."},
      "metadata": {"source": "web_scrape", "importance": "high"}
    },
    {
      "agent_id": "demo-research-agent",
      "agent_name": "Market Research Agent",
      "agent_type": "research",
      "framework": "autogen",
      "event_type": "decision",
      "event_data": {"decision": "Recommend accelerating agent observability feature roadmap", "reasoning": "Competitor analysis shows market demand growing 23% YoY"},
      "metadata": {"confidence": 0.88}
    }
  ]
}
```

Then:

```bash
curl -X POST http://localhost:8000/api/v1/events/ingest/batch ^
  -H "Content-Type: application/json" ^
  -d @scripts\seed-data.json
```

## 3. Verification

### 3a. Open the UI

```
http://localhost:3000
```

The dark-mode dashboard should show:
- Dashboard tab: stats cards (agents, events, errors)
- Graph Explorer tab: force-directed graph (may be empty if cognee hasn't
  finished processing yet — cognee entity extraction is async)
- Agents tab: click an agent to see their trace
- Query tab: ask "What just happened?" or "Why did the coding agent fail?"

### 3b. Test the API directly

```powershell
# Health
curl http://localhost:8000/health

# List agents
curl http://localhost:8000/api/v1/agents/

# Get agent trace
curl http://localhost:8000/api/v1/agents/demo-support-agent/traces

# Natural language query
curl -X POST http://localhost:8000/api/v1/query/ ^
  -H "Content-Type: application/json" ^
  -d "{\"query\":\"Why did the coding agent fail?\",\"agent_id\":\"demo-coding-agent\"}"

# Graph exploration
curl -X POST http://localhost:8000/api/v1/graph/explore ^
  -H "Content-Type: application/json" ^
  -d "{\"limit\":50}"

# Causality chain (replace with an actual event_id from the traces above)
curl http://localhost:8000/api/v1/graph/events/<event_id>/causality

# Downstream impact
curl http://localhost:8000/api/v1/graph/nodes/agent%3Ademo-support-agent/impact
```

## 4. Instrumenting a Real Agent

```python
from cognitionos import CognitionOSClient, AgentTracer

client = CognitionOSClient(api_url="http://localhost:8000")
tracer = AgentTracer(
    client=client,
    agent_id="my-agent-001",
    agent_name="My Custom Agent",
    agent_type="custom",
    framework="langgraph",
)

with tracer.trace_prompt("User asks about account balance"):
    with tracer.trace_memory_retrieval("mem-003", "User account data retrieved"):
        with tracer.trace_tool_call("get_balance", {"user_id": "42"}, {"balance": 150.0}):
            balance = get_balance("42")
        with tracer.trace_decision("Show balance", "User requested it"):
            with tracer.trace_output(f"Your balance is ${balance}"):
                pass
```

Each event is automatically sent to the API, which stores it in cognee and
ClickHouse.

### Using decorators

```python
from cognitionos import instrument_agent, instrument_tool_call
from cognitionos import CognitionOSClient

client = CognitionOSClient()

@instrument_agent(client, agent_id="decorated-agent")
def my_agent(user_input: str):
    result = process(user_input)
    return result

@instrument_tool_call(client, agent_id="decorated-agent", tool_name="data_lookup")
def lookup_data(query: str):
    return db.query(query)
```

## 5. Logs & Debugging

```bash
# API logs
docker compose logs -f api

# Neo4j (see cypher queries)
docker compose logs -f neo4j

# Check Neo4j data via browser
# http://localhost:7474 (neo4j / cognitionos-dev)

# Cognee logs (written to file on the API container)
docker compose exec api cat /root/.cognee/logs/*.log

# Check ClickHouse data
docker compose exec clickhouse clickhouse-client --query "SELECT count(*) FROM cognitionos.agent_events"
```

## 6. Troubleshooting

### Cognee initialization fails

```
{"cognee": false} in /health response
```

**Causes:** missing or invalid `OPENAI_API_KEY`, Neo4j unreachable, Python
version outside 3.10–3.14.

**Fix:** The API operates in fallback mode — cognee calls are skipped and raw
Neo4j Cypher is used instead. Set `OPENAI_API_KEY` and restart the API
container:

```bash
docker compose stop api
set OPENAI_API_KEY=sk-...
docker compose up -d api
```

### "setuptools" or "pkg_resources" errors

Cognee requires `setuptools<76` for `pkg_resources`. If you see:

```
ModuleNotFoundError: No module named 'pkg_resources'
```

Fix:

```bash
pip install setuptools==75.8.2
```

### Neo4j connection refused

Ensure Neo4j is healthy:

```bash
docker compose ps neo4j
docker compose logs neo4j
```

Neo4j Enterprise takes ~20 seconds to start on first run. Wait and retry.

### ClickHouse connection error

ClickHouse may not be ready when the API starts. The API logs a warning but
continues. Events are still stored in Neo4j/cognee.

### Frontend shows empty graph

The Graph Explorer calls `POST /api/v1/graph/explore`. If no events have been
ingested, it returns empty arrays. Run the seed script to add demo data.

If cognee is processing, nodes may appear after a delay (cognee entity
extraction is async). The fallback path should return nodes immediately from
Neo4j.

### Kafka errors (non-fatal)

If Kafka is not healthy, the API logs warnings but continues. Events are still
stored in cognee and ClickHouse. Kafka is used for downstream consumers
(analytics pipeline, security event stream) — not required for core graph
operations.

## 7. Cleanup

```bash
# Stop everything (preserves volumes)
docker compose down

# Stop and delete all data
docker compose down -v

# Remove unused images
docker image prune -a
```

## 8. API Reference (Quick)

| Endpoint | Method | Example |
|----------|--------|---------|
| `/health` | GET | Check service health |
| `/api/v1/events/ingest` | POST | `{"agent_id":"a1","event_type":"prompt","event_data":{...}}` |
| `/api/v1/events/ingest/batch` | POST | `{"events":[...]}` |
| `/api/v1/agents/` | GET | `?limit=50&offset=0` |
| `/api/v1/agents/{id}` | GET | Agent summary + cognee summary |
| `/api/v1/agents/{id}/traces` | GET | `?limit=100` |
| `/api/v1/agents/{id}/impact` | GET | Downstream impact chains |
| `/api/v1/query/` | POST | `{"query":"Why did X fail?","agent_id":"a1"}` |
| `/api/v1/graph/explore` | POST | `{"limit":50}` |
| `/api/v1/graph/events/{id}/causality` | GET | Causality chain |
| `/api/v1/graph/nodes/{id}/impact` | GET | Impact analysis |

Full OpenAPI docs at `http://localhost:8000/docs`.

## 9. Project Map

```
cognitionos/
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py                 # FastAPI app, lifespan, routers
│       ├── config.py               # Pydantic settings
│       ├── dependencies.py         # DI wiring
│       ├── api/
│       │   ├── events.py           # Ingest endpoints
│       │   ├── agents.py           # Agent query endpoints
│       │   ├── query.py            # NL query endpoint
│       │   └── graph.py            # Graph exploration endpoints
│       ├── core/
│       │   ├── database.py         # CogneeEngine, Neo4j, Redis, ClickHouse
│       │   └── kafka.py            # Producer/Consumer
│       ├── models/
│       │   ├── events.py           # IngestEvent, SecurityAlert
│       │   └── graph.py            # AgentEvent, QueryRequest, NodeType, etc.
│       └── services/
│           ├── graph_service.py     # Cognee remember/recall + fallback
│           ├── query_engine.py      # NL query with caching + cognee recall
│           └── security_scanner.py  # Prompt injection, tool abuse, etc.
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   └── src/
│       ├── app/
│       │   ├── layout.tsx           # Root layout (dark theme)
│       │   ├── page.tsx            # Navigation + view router
│       │   └── globals.css         # CSS variables, Tailwind
│       ├── components/
│       │   ├── Dashboard.tsx       # Stats + recent agents
│       │   ├── GraphExplorer.tsx   # Force-directed graph
│       │   ├── AgentList.tsx       # Agent list + traces
│       │   └── QueryBar.tsx        # NL query + results
│       └── lib/
│           ├── api.ts              # API client
│           └── types.ts            # TypeScript interfaces
├── sdk/
│   ├── setup.py
│   └── cognitionos/
│       ├── __init__.py
│       ├── client.py               # HTTP client
│       ├── tracer.py               # AgentTracer (context managers)
│       └── decorators.py           # @instrument_agent, @instrument_tool_call
├── scripts/
│   ├── seed-data.json              # Demo data payload
│   └── seed-data.ps1               # PowerShell seed script
├── docker-compose.yml
├── architecture.md
├── run.md
└── README.md
```
