# CognitionOS Architecture

## Philosophy

CognitionOS is the operating system for AI agents. The architecture follows a
wedge strategy: **Phase 1 (Agent Observability Graph)** is the entry point,
built on top of **cognee** as the memory and knowledge graph engine. Cognee
handles auto-extraction of entities and relationships from unstructured agent
event text, while CognitionOS provides the intelligence, observability,
runtime, and application layers above it.

```
CognitionOS = Intelligence + Observability + Runtime + Applications
Cognee      = Memory + Knowledge Graph substrate
```

## High-Level Architecture

```
┌────────────────────────────────────────────────────────┐
│                     Frontend (Next.js)                  │
│  ┌──────────┐ ┌──────────────┐ ┌────────┐ ┌─────────┐ │
│  │Dashboard  │ │Graph Explorer│ │Agents  │ │Query    │ │
│  │(stats)    │ │(force graph) │ │(traces)│ │(NL→Cog) │ │
│  └──────────┘ └──────────────┘ └────────┘ └─────────┘ │
└──────────────────────┬─────────────────────────────────┘
                       │ HTTP (fetch)
                       ▼
┌────────────────────────────────────────────────────────┐
│                 FastAPI Backend (port 8000)              │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────┐ │
│  │Events API│ │Agents API│ │Query API │ │Graph API   │ │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └──────┬─────┘ │
│       │            │            │              │        │
│  ┌────▼────────────▼────────────▼──────────────▼─────┐ │
│  │              GraphService / QueryEngine            │ │
│  │  Cognee remember/recall/search  ←→  Neo4j Cypher  │ │
│  │           (primary)               (fallback)       │ │
│  └────────────────────┬────────────────────────────┘ │
│  ┌────────────────────┴────────────────────────────┐ │
│  │              SecurityScanner                     │ │
│  │  Prompt injection │ Tool abuse │ Memory poison   │ │
│  └────────────────────┬────────────────────────────┘ │
│  ┌────────────────────┴────────────────────────────┐ │
│  │              Kafka Producer                      │ │
│  └─────────────────────────────────────────────────┘ │
└──────────────────────┬─────────────────────────────────┘
                       │
     ┌─────────────────┼──────────────────┐
     ▼                 ▼                  ▼
┌──────────┐ ┌──────────────┐ ┌──────────────────┐
│  Neo4j   │ │  ClickHouse  │ │     Redis         │
│  Graph   │ │  Analytics   │ │     Cache          │
│  DB      │ │  (timeseries)│ │  (query cache)    │
└──────────┘ └──────────────┘ └──────────────────┘
     ▲
     │
┌────┴──────────┐
│  Cognee       │
│  Engine       │
│  - LLM extr.  │
│  - Embeddings │
│  - Graph nav  │
└───────────────┘
```

## Tech Stack

### Backend

| Component | Technology | Version | Role |
|-----------|-----------|---------|------|
| Framework | FastAPI | 0.115.6 | Async REST server |
| Server | uvicorn | 0.34.0 | ASGI |
| Validation | pydantic | 2.10.4 | Request/response models |
| Config | pydantic-settings | 2.7.1 | Env-based settings |
| Graph Memory | cognee | >=1.2.0 | Entity extraction, graph building, recall |
| Graph DB | neo4j (driver) | 5.26.1 | Graph database (primary + fallback) |
| Cache | redis | 5.2.1 | Async query result caching |
| Analytics | clickhouse-driver | 0.2.7 | Time-series event store |
| Streaming | kafka-python | 2.0.2 | Event pipeline |
| AI | openai | 1.56.1 | LLM for cognee entity extraction |
| Auth | fastapi-users | >=12.0.0 | User management |
| DB ORM | SQLAlchemy | 2.0.36 | Auth/user storage (SQLite) |
| Migrations | alembic | 1.14.0 | Schema migrations |
| Logging | structlog | 24.4.0 | Structured logging |
| Metrics | prometheus-client | 0.21.1 | /metrics endpoint |
| Serialization | orjson | 3.10.12 | Fast JSON |
| Async HTTP | httpx | 0.28.1 | Outbound requests |
| Retry | tenacity | 9.0.0 | Resilient connections |

### Frontend

| Component | Technology | Version | Role |
|-----------|-----------|---------|------|
| Framework | Next.js | 14.2.0 | React SSR/SPA |
| UI | React | 18.3.1 | Component library |
| Graph vis | react-force-graph-2d | 1.25.10 | Force-directed graph |
| Icons | lucide-react | 0.460.0 | SVG icons |
| CSS | Tailwind CSS | 3.4.0 | Utility-first styling |
| Styling | clsx | 2.1.1 | Class name composition |
| Language | TypeScript | 5.5.0 | Type safety |
| PostCSS | autoprefixer + postcss | latest | CSS processing |

### Infrastructure

| Component | Image/Tech | Version | Role |
|-----------|-----------|---------|------|
| Graph DB | neo4j | 5-enterprise | Knowledge graph storage |
| Coordination | zookeeper | 7.5.0 | Kafka coordinator |
| Stream | kafka | 7.5.0 | Event streaming |
| Cache | redis | 7-alpine | Query result cache |
| Analytics | clickhouse-server | 24.1 | Time-series analytics |
| Container | Docker Compose | 3.9 | Orchestration |

### SDK (Python)

| Component | Purpose |
|-----------|---------|
| `CognitionOSClient` | HTTP client for the API |
| `AgentTracer` | Context-manager-based tracing for agents |
| `trace_agent` | Standalone context manager (auto-creates client) |
| `@instrument_agent` | Decorator for agent functions |
| `@instrument_tool_call` | Decorator for tool functions |

## Layer Breakdown

### 1. Graph Memory Layer (cognee)

Cognee is the core intelligence substrate. It handles:

- **`remember()`** — Takes natural language text, extracts entities and
  relationships via LLM, stores them in the graph database. Called from
  `GraphService.store_event()` with serialized event text.

- **`recall()`** — Takes a natural language query, auto-routes to the best
  search strategy (graph traversal, vector similarity, hybrid, etc.). Used for
  agent traces, graph exploration, query answering.

- **`search()`** — Fine-grained search with explicit `SearchType` selection.
  Used internally by the QueryEngine.

- **SearchTypes used:**
  | SearchType | When |
  |------------|------|
  | `GRAPH_COMPLETION` | General "what" questions |
  | `GRAPH_COMPLETION_COT` | "Why" / root cause questions |
  | `GRAPH_COMPLETION_DECOMPOSITION` | Impact / downstream analysis |
  | `SUMMARIES` | Agent summaries |
  | `AGENTIC_COMPLETION` | Complex multi-step queries |

- **Dataset isolation:** Each agent's events are stored in a cognee dataset
  named `agent_{agent_id}`, allowing per-agent recall while maintaining
  cross-agent graph connections.

- **Fallback strategy:** Every cognee call is wrapped in try/except. If cognee
  fails, the system falls back to direct Neo4j Cypher queries executed via
  `neo4j_conn.get_session()`.

### 2. Event Ingestion Pipeline

```
SDK / API Client
  │
  │ POST /api/v1/events/ingest
  ▼
Events API (events.py)
  │
  ├──► GraphService.store_event()
  │      ├──► cognee.remember()  (primary: entity extraction + graph)
  │      │     └── fallback: _store_event_direct() (raw Cypher)
  │      │
  │      └──► ClickHouse INSERT (analytics)
  │
  ├──► Kafka producer (agent_events topic)
  │
  └──► SecurityScanner.scan_event()
         ├── prompt injection (regex)
         ├── tool abuse rate-limit
         ├── memory poisoning
         └── behavioral anomaly
              └── alerts → Kafka (security_events topic)
```

### 3. Query Engine

```
QueryRequest
  │
  ├──► Redis cache check (key = f"query:{hash}:{agent_id}")
  │
  ├──► _retrieve_graph_context()
  │      ├──► cognee.recall(GRAPH_COMPLETION_DECOMPOSITION)
  │      └── fallback: GraphService.get_agent_trace() (Cypher)
  │
  ├──► _answer_with_cognee()
  │      ├──► cognee.recall(GRAPH_COMPLETION_COT if "why" else GRAPH_COMPLETION)
  │      │      └── includes global_context_index for richer answers
  │      └── fallback: _fallback_answer() (summary of raw events)
  │
  └──► Redis SETEX (cache for 60s)
```

### 4. Security Scanner

Four independent scan modules, all running synchronously on ingest:

| Scanner | Triggers on | Detection method | Alert severity |
|---------|-------------|------------------|----------------|
| Prompt injection | `prompt` events | Regex patterns (ignore previous, override, etc.) | High |
| Tool abuse | `tool_call` events | Rate-limit check (100 calls/min per tool) | Medium |
| Memory poisoning | `memory_storage` events | Keyword detection + graph propagation check | Critical/High |
| Behavioral anomaly | `decision` events | Keyword detection (delete, drop, rm -rf, etc.) | Critical |

### 5. API Routes

| Method | Path | Description | Handler |
|--------|------|-------------|---------|
| POST | `/api/v1/events/ingest` | Ingest single event | `events.ingest_event` |
| POST | `/api/v1/events/ingest/batch` | Ingest batch | `events.ingest_batch` |
| GET | `/api/v1/agents/` | List agents | `agents.list_agents` |
| GET | `/api/v1/agents/{id}` | Agent summary | `agents.get_agent` |
| GET | `/api/v1/agents/{id}/traces` | Agent trace | `agents.get_agent_traces` |
| GET | `/api/v1/agents/{id}/impact` | Agent downstream impact | `agents.get_agent_impact` |
| POST | `/api/v1/query/` | Natural language query | `query.query_graph` |
| POST | `/api/v1/graph/explore` | Explore graph | `graph.explore_graph` |
| GET | `/api/v1/graph/nodes/{id}/impact` | Node impact chains | `graph.get_node_impact` |
| GET | `/api/v1/graph/events/{id}/causality` | Event causality chain | `graph.get_causality_chain` |
| GET | `/api/v1/search/` | Hybrid search (planned) | — |
| GET | `/health` | Health check | `main.health` |

### 6. Data Flow (End-to-End)

```
Agent Action
  │
  ▼
SDK: AgentTracer context manager
  │  trace_prompt / trace_tool_call / trace_decision / trace_output
  │
  ▼
HTTP POST → FastAPI
  │
  ├─────────────────────────────────────────────┐
  │                                             │
  ▼                                             ▼
cognee.remember(text, dataset="agent_X")    ClickHouse INSERT
  │                                             │
  ▼                                             ▼
LLM extracts entities + relationships       Stored for analytics
  │
  ▼
Neo4j nodes + edges created
  │
  ▼
User queries via QueryBar (UI)
  │
  ▼
cognee.recall(query, dataset="agent_X")
  │
  ├─► Answer text
  ├─► Trace path (evidence chain)
  ├─► Graph nodes + edges (visual context)
  │
  ▼
UI displays: answer + trace list + force graph
```

### 7. Frontend Component Tree

```
layout.tsx (dark theme, RootLayout)
└── page.tsx (navigation sidebar + view router)
    ├── Dashboard.tsx (stats cards + recent agents table)
    ├── GraphExplorer.tsx (force-directed graph + node inspector)
    ├── AgentList.tsx (agent list + trace viewer)
    └── QueryBar.tsx (NL input + example queries + results)
```

### 8. Cognee Engine Initialization

On FastAPI startup (`main.py` lifespan):

```python
# database.py :: CogneeEngine
cognee.config.set_llm_provider("openai")
cognee.config.set_llm_model("gpt-4o-mini")
cognee.config.set_embedding_provider("fastembed")
cognee.config.set_embedding_model("BAAI/bge-small-en-v1.5")
cognee.config.set_graph_database_provider("neo4j")
cognee.config.set_graph_db_config({
    "graph_database_url": "bolt://neo4j:7687",
    "graph_database_username": "neo4j",
    "graph_database_password": "cognitionos-dev",
})
```

If `OPENAI_API_KEY` is not set, cognee operates in degraded mode (no LLM
entity extraction — falls back to embedding-only recall and Neo4j Cypher).

### 9. Event Text Serialization

Before `cognee.remember()`, structured events are serialized to natural
language via `GraphService._event_to_text()`:

| Event type | Serialized format |
|-----------|------------------|
| prompt | `[PROMPT] Agent X received prompt: ...` |
| memory_retrieval | `[MEMORY_RETRIEVAL] Agent X retrieved memory mem-001: ...` |
| memory_storage | `[MEMORY_STORAGE] Agent X stored memory mem-002: ...` |
| tool_call | `[TOOL_CALL] Agent X called tool get_order with input {...} and got output {...}` |
| decision | `[DECISION] Agent X made decision: Approve refund. Reasoning: ...` |
| output | `[OUTPUT] Agent X generated output: ...` |
| error | `[ERROR] Agent X encountered error: ...` |

This ensures cognee's LLM receives clean, structured text for optimal entity
and relationship extraction.

### 10. Infrastructure Architecture

```
┌─────────────────────────────────────────────┐
│           Docker Compose Network             │
│                                             │
│  ┌──────────┐   ┌──────────┐               │
│  │  Neo4j   │   │  Redis   │               │
│  │ :7474    │   │ :6379    │               │
│  │ :7687    │   └──────────┘               │
│  └──────────┘                              │
│  ┌──────────┐   ┌──────────────┐           │
│  │Zookeeper │──►│   Kafka      │           │
│  │ :2181    │   │ :9092        │           │
│  └──────────┘   └──────────────┘           │
│  ┌────────────┐  ┌──────────────────┐      │
│  │ ClickHouse │  │  FastAPI (uvicorn)│      │
│  │ :8123/9000 │  │  :8000          │      │
│  └────────────┘  └────────┬─────────┘      │
│                           │                │
│                    ┌──────▼──────┐         │
│                    │  Next.js    │         │
│                    │  :3000      │         │
│                    └─────────────┘         │
└─────────────────────────────────────────────┘
```

### 11. Key Design Decisions

1. **Cognee-first, Neo4j fallback** — All graph operations attempt cognee
   first. If cognee fails (e.g., misconfigured, API error), direct Cypher
   queries keep the system running.

2. **Dual event storage** — Events go to both cognee (graph) and ClickHouse
   (analytics). This separates OLTP/graph traversal from OLAP/time-series
   queries.

3. **Dataset isolation** — Each agent gets its own cognee dataset
   (`agent_{id}`). This allows per-agent recall without cross-contamination
   while still building a unified global graph for cross-agent queries.

4. **Synchronous security scanning** — Scanners run inline during ingest,
   not in Kafka consumers, to provide immediate alert feedback in the API
   response.

5. **Event→Text→Cognee** — Structured events are converted to natural
   language before being passed to cognee. This works better with cognee's
   LLM-based entity extraction than raw JSON.

6. **Redis query caching** — Identical queries from the same agent are cached
   for 60 seconds (key: `f"query:{hash}:{agent_id}"`).

7. **No hard cognee dependency in Docker** — The API container does not
   require cognee at build time; it's installed at runtime via requirements.txt.
   If cognee is unavailable, the API still works with Cypher fallback.
