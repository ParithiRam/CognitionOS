# CognitionOS

The Operating System for AI Agents, Software, Data, and Organizations.

> **Cognee + CognitionOS**  
> Cognee is the memory and knowledge graph engine.  
> CognitionOS is the intelligence, observability, and runtime layer built on top.

## Architecture

```
               Frontend (Next.js)
                   |
          Graph Explorer UI
                   |
       ----------------------
       |                    |
   Graph API          Query Engine
       |                    |
       ----------------------
                   |
        Cognee Memory Engine
     (remember / recall / search)
                   |
       ----------------------
       |         |          |
    Neo4j     Vector DB   Session
    Graph     (LanceDB)   (Redis)
```

**Cognee** handles:
- Auto-extracting entities & relationships from agent events via LLM
- Building and querying the knowledge graph
- Vector search + graph traversal + session memory
- Multi-user dataset isolation

**CognitionOS** handles:
- Agent event ingestion API + SDK
- Agent observability dashboard
- Security scanning (prompt injection, memory poisoning, tool abuse)
- Natural language query engine
- Real-time event pipeline (Kafka, ClickHouse)

## Quick Start

```bash
# Prerequisites: Docker, Python 3.11+
# Set your OpenAI API key
export OPENAI_API_KEY="sk-..."

# Start infrastructure
docker-compose up -d

# Seed demo data
./scripts/seed-data.sh

# Open the UI
open http://localhost:3000
```

## SDK Usage

```python
from cognitionos import CognitionOSClient, AgentTracer

client = CognitionOSClient(api_url="http://localhost:8000")
tracer = AgentTracer(client, agent_id="my-agent", agent_name="My Agent")

with tracer.trace_prompt("Help customer with refund"):
    with tracer.trace_memory_retrieval("mem-001", "Customer history"):
        with tracer.trace_tool_call("get_order", {"id": "123"}):
            result = get_order("123")
        with tracer.trace_decision("Approve refund", "Within policy"):
            with tracer.trace_output("Refund approved"):
                pass
```

Events are automatically stored in the **Cognee knowledge graph** via the API.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST   | `/api/v1/events/ingest` | Ingest a single agent event → stored in Cognee graph |
| POST   | `/api/v1/events/ingest/batch` | Ingest multiple events |
| GET    | `/api/v1/agents/` | List all agents |
| GET    | `/api/v1/agents/{id}` | Get agent summary (graph + Cognee) |
| GET    | `/api/v1/agents/{id}/traces` | Get agent trace via Cognee recall |
| POST   | `/api/v1/query/` | Natural language query via Cognee recall |
| POST   | `/api/v1/graph/explore` | Explore knowledge graph |
| GET    | `/api/v1/graph/events/{id}/causality` | Get causality chain |

## Phases (per the product plan)

1. **Agent Observability** (MVP) — Trace why agents make decisions via Cognee graph
2. **Memory Observatory** — Find toxic/stale memories, understand knowledge propagation
3. **MCP Intelligence Layer** — Tool discovery and dependency mapping
4. **Security Graph** — Prompt injection, memory poisoning, tool abuse detection
5. **Software Intelligence** — Connect code, deployments, incidents, and revenue
6. **Company Brain** — Organizational memory across all tools
