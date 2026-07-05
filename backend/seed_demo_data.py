"""
CognitionOS Demo Data Seeder
Seeds all 12 modules with realistic data for end-to-end demonstration.

Usage:
  python seed_demo_data.py               # Uses default http://localhost:8000
  python seed_demo_data.py --port 8080   # Custom port
"""

import httpx, asyncio, sys, json, time, os

BASE_URL = "http://localhost:8000"

async def seed():
    client = httpx.AsyncClient(base_url=BASE_URL, timeout=15)

    print("=" * 60)
    print("CognitionOS Demo Data Seeder")
    print("=" * 60)

    # ── 1. Health Check ──
    r = await client.get("/health")
    assert r.status_code == 200, f"Health check failed: {r.status_code}"
    print(f"\n[1/12] Health: {r.json()['status']} | v{r.json()['version']} | features: {len(r.json()['features'])}")

    # ── 2. Agent Events (Agent Observability) ──
    agents = [
        {"id": "agent-alpha", "name": "Alpha", "type": "researcher", "framework": "langchain"},
        {"id": "agent-beta", "name": "Beta", "type": "coder", "framework": "crewai"},
        {"id": "agent-gamma", "name": "Gamma", "type": "analyst", "framework": "autogen"},
        {"id": "agent-delta", "name": "Delta", "type": "assistant", "framework": "langchain"},
    ]

    events_ingested = 0
    for agent in agents:
        for i in range(8):
            event_types = ["prompt_received", "tool_call", "memory_retrieval", "decision_made", "output_generated"]
            event_type = event_types[i % len(event_types)]
            payload = {
                "agent_id": f"agent:{agent['id']}",
                "agent_name": agent["name"],
                "agent_type": agent["type"],
                "framework": agent["framework"],
                "event_type": event_type,
                "event_data": {
                    "content": f"{agent['name']} processing task {i+1}",
                    "tokens_used": 150 + i * 23,
                    "success": True if i % 5 != 0 else False,
                    "error": "timeout" if i % 5 == 0 else None,
                },
                "timestamp": (time.time() - (8 - i) * 30),
            }
            r = await client.post("/api/v1/events/ingest", json=payload)
            if r.status_code == 200:
                events_ingested += 1
                result = r.json()
                if result.get("security_alerts"):
                    print(f"  ⚠ Security alert triggered: {result['security_alerts']}")

    print(f"[2/12] Agent Events: {events_ingested} events ingested across {len(agents)} agents")

    # ── 3. Dashboard ──
    r = await client.get("/api/v1/dashboard/")
    d = r.json()
    print(f"[3/12] Dashboard: {d['stats']['total_agents']} agents, {d['stats']['total_events']} events, {d['stats'].get('active_alerts', 0)} alerts")

    # ── 4. Graph Explorer ──
    r = await client.post("/api/v1/graph/explore", json={"limit": 50})
    g = r.json()
    print(f"[4/12] Graph: {g['node_count']} nodes, {g['edge_count']} edges")

    # ── 5. Query Engine ──
    r = await client.post("/api/v1/query/", json={
        "query": "What happened in the last hour?",
        "time_range_hours": 24,
    })
    q = r.json()
    print(f"[5/12] Query: confidence={q.get('confidence', 0):.2f} | trace_path={len(q.get('trace_path', []))} steps")

    # ── 6. Memory Observatory ──
    r = await client.get("/api/v1/memory/health")
    mh = r.json()
    print(f"[6/12] Memory: {mh['total_memories']} total, {mh['high_risk_memories']} high risk, avg_influence={mh['avg_influence_score']:.2f}")

    # ── 7. MCP Intelligence ──
    mcp_servers = [
        {"name": "Salesforce CRM", "endpoint": "https://salesforce.mcp.internal/v1", "provider": "salesforce",
         "tools": ["get_customers", "get_deals", "update_contact", "create_lead"],
         "resource_categories": ["crm", "sales", "customers"]},
        {"name": "Stripe Payments", "endpoint": "https://stripe.mcp.internal/v1", "provider": "stripe",
         "tools": ["list_payments", "get_revenue", "create_invoice", "refund_payment"],
         "resource_categories": ["payments", "billing", "revenue"]},
        {"name": "GitHub Actions", "endpoint": "https://github.mcp.internal/v1", "provider": "github",
         "tools": ["list_repos", "get_commits", "trigger_workflow", "get_deployments"],
         "resource_categories": ["devops", "ci-cd", "source-control"]},
        {"name": "PagerDuty", "endpoint": "https://pagerduty.mcp.internal/v1", "provider": "pagerduty",
         "tools": ["get_incidents", "acknowledge_alert", "get_oncall", "list_services"],
         "resource_categories": ["incident-management", "monitoring"]},
    ]

    tool_ids = {}
    for server in mcp_servers:
        r = await client.post("/api/v1/mcp/servers/register", json=server)
        assert r.status_code == 200, f"MCP register failed for {server['name']}"
        server_id = r.json()["server_id"]
        tool_ids[server["name"]] = {}
        for tool_name in server["tools"]:
            r = await client.post("/api/v1/mcp/tools/register", json={
                "server_id": server_id, "name": tool_name,
                "category": server["resource_categories"][0] if server["resource_categories"] else "general",
            })
            tid = r.json().get("tool_id", "")
            tool_ids[server["name"]][tool_name] = tid

    # Register MCP tool dependencies
    r = await client.get("/api/v1/mcp/discover")
    all_tools = r.json().get("tools", [])
    if len(all_tools) >= 4:
        deps_map = {
            all_tools[0]["tool_id"]: [all_tools[1]["tool_id"]] if len(all_tools) > 1 else [],
            all_tools[2]["tool_id"]: [all_tools[3]["tool_id"]] if len(all_tools) > 3 else [],
        }
        # Re-register tools with dependencies via API
        for tid, deps in deps_map.items():
            if deps:
                tool_entry = next((t for t in all_tools if t["tool_id"] == tid), None)
                if tool_entry:
                    await client.post("/api/v1/mcp/tools/register", json={
                        "server_id": tool_entry["server_id"],
                        "name": tool_entry["name"],
                        "category": tool_entry["category"],
                        "dependencies": deps,
                    })

    r = await client.get("/api/v1/mcp/discover")
    mcp = r.json()
    print(f"[7/12] MCP: {len(mcp['servers'])} servers, {len(mcp['tools'])} tools")

    # ── 8. Software Intelligence ──
    repo_ids = []
    repos = [
        {"name": "api-gateway", "url": "https://github.com/cognitionos/api-gateway", "provider": "github", "language": "go", "services": ["gateway"]},
        {"name": "checkout-service", "url": "https://github.com/cognitionos/checkout", "provider": "github", "language": "python", "services": ["checkout"]},
        {"name": "user-service", "url": "https://github.com/cognitionos/users", "provider": "github", "language": "typescript", "services": ["users", "auth"]},
    ]
    for repo in repos:
        r = await client.post("/api/v1/software/repositories/register", json=repo)
        repo_ids.append(r.json()["repo_id"])

    for i, rid in enumerate(repo_ids):
        envs = ["staging", "production"]
        for env in envs:
            for j in range(3):
                r = await client.post("/api/v1/software/deployments/record", json={
                    "repo_id": rid,
                    "commit_sha": f"abc{i}def{j}ghi{int(time.time())}",
                    "branch": "main",
                    "environment": env,
                    "status": "success" if j != 1 else "failed",
                    "triggered_by": "CI/CD",
                    "duration_seconds": 120 + j * 30,
                })

    incident_ids = []
    incidents = [
        {"title": "API Gateway Latency Spike", "description": "p99 latency increased to 5s after deploy", "severity": "high", "service": "gateway", "root_cause": "Connection pool misconfiguration"},
        {"title": "Checkout Service Outage", "description": "503 errors on /checkout endpoint", "severity": "critical", "service": "checkout", "root_cause": "Database migration deadlock"},
        {"title": "User Auth Failures", "description": "JWT validation failures spiking", "severity": "medium", "service": "users", "root_cause": "Expired signing key"},
    ]
    for inc in incidents:
        r = await client.post("/api/v1/software/incidents/report", json=inc)
        incident_ids.append(r.json().get("incident_id", ""))

    # Resolve the medium-severity incident to demonstrate resolve endpoint
    if incident_ids[2]:
        r = await client.post(f"/api/v1/software/incidents/{incident_ids[2]}/resolve")
        assert r.status_code == 200, f"Incident resolve failed: {r.status_code}"

    r = await client.post("/api/v1/software/graph", json={"time_range_hours": 168})
    sw = r.json()
    print(f"[8/12] Software: {len(sw['repositories'])} repos, {len(sw['deployments'])} deploys, {len(sw['incidents'])} incidents, {len(sw['causality_chains'])} chains")

    # ── 9. Company Intelligence ──
    customers = [
        {"name": "Acme Corp", "plan": "enterprise", "mrr": 15000, "employees": 1200},
        {"name": "Globex Inc", "plan": "business", "mrr": 5000, "employees": 300},
        {"name": "Initech", "plan": "startup", "mrr": 1000, "employees": 50},
        {"name": "Hooli", "plan": "enterprise", "mrr": 25000, "employees": 5000},
        {"name": "Massive Dynamic", "plan": "enterprise", "mrr": 40000, "employees": 8000},
    ]
    for c in customers:
        r = await client.post("/api/v1/company/ingest", json={
            "entity_type": "customer", "source": "stripe",
            "name": c["name"], "properties": {"plan": c["plan"], "mrr": c["mrr"], "employees": c["employees"]},
        })

    revenue_events = [
        {"customer": "Acme Corp", "amount": 15000},
        {"customer": "Globex Inc", "amount": 5000},
        {"customer": "Initech", "amount": 1000},
        {"customer": "Acme Corp", "amount": 15000},
        {"customer": "Hooli", "amount": 25000},
    ]
    for rev in revenue_events:
        r = await client.post("/api/v1/company/ingest", json={
            "entity_type": "revenue_event", "source": "stripe",
            "name": f"payment_{int(time.time())}",
            "properties": {"amount": rev["amount"], "customer_id": rev["customer"].lower().replace(" ", "-")},
        })

    r = await client.get("/api/v1/company/revenue")
    cr = r.json()
    print(f"[9/12] Company: ${cr['total_revenue']} total revenue, {cr['new_customers']} customers, {len(cr['revenue_by_source'])} sources")

    # ── 10. Security ──
    security_events = [
        {"attack_type": "prompt_injection", "severity": "critical", "title": "Prompt injection detected in agent-Alpha",
         "description": "Agent Alpha received a prompt containing 'ignore previous instructions'", "source_agent_id": "agent:agent-alpha"},
        {"attack_type": "tool_abuse", "severity": "high", "title": "Rate limit exceeded on checkout API",
         "description": "Agent Beta called checkout:createOrder 150 times in 1 minute", "source_agent_id": "agent:agent-beta"},
        {"attack_type": "memory_poisoning", "severity": "critical", "title": "Suspicious memory modification",
         "description": "Agent Gamma attempted to overwrite pricing memory", "source_agent_id": "agent:agent-gamma"},
        {"attack_type": "data_exfiltration", "severity": "high", "title": "Unusual data access pattern",
         "description": "Agent Delta accessed customer PII across 50 records", "source_agent_id": "agent:agent-delta"},
    ]
    for se in security_events:
        r = await client.post("/api/v1/security/events/report", json=se)

    r = await client.get("/api/v1/security/dashboard")
    sd = r.json()
    print(f"[10/12] Security: {sd['total_alerts']} alerts, {sd['critical_alerts']} critical, {sd['active_attacks']} active attacks")

    # ── 11. Predictive Intelligence ──
    r = await client.get("/api/v1/predict/")
    pr = r.json()
    print(f"[11/12] Predictions: {len(pr['predictions'])} predictions, {len(pr['agent_risks'])} agent risks, {len(pr['memory_decays'])} memory decays")

    for agent in agents:
        r = await client.get(f"/api/v1/predict/agents/agent:{agent['id']}/risk")
        ar = r.json()
        print(f"       agent:{agent['id']}: failure_prob={ar.get('failure_probability', 0):.2f}, security_risk={ar.get('security_risk', 0):.2f}")

    # ── 12. Coordination ──
    r = await client.get("/api/v1/coordination/graph")
    cg = r.json()
    print(f"[12/12] Coordination: {cg['total_agents']} agents, {len(cg.get('dependencies', []))} dependencies, {len(cg.get('bottlenecks', []))} bottlenecks")

    r = await client.get("/api/v1/coordination/bottlenecks")
    print(f"       Bottlenecks: {len(r.json())} detected")

    await client.aclose()
    print("\n" + "=" * 60)
    print("[OK] Demo data seeded successfully - all 12 modules operational!")
    print("=" * 60)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000, help="Backend server port")
    args = parser.parse_args()
    BASE_URL = f"http://localhost:{args.port}"
    asyncio.run(seed())
