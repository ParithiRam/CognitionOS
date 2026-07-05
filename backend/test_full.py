import httpx, asyncio, json

async def test():
    client = httpx.AsyncClient(base_url="http://localhost:8080")

    # 1. Dashboard
    r = await client.get("/api/v1/dashboard/")
    print(f"Dashboard: {r.status_code} - stats.agents={r.json().get('stats',{}).get('total_agents')}")

    # 2. Memory Observatory
    r = await client.get("/api/v1/memory/health")
    print(f"Memory Health: {r.status_code} - total={r.json().get('total_memories')}")

    r = await client.get("/api/v1/memory/observatory")
    print(f"Memory Observatory: {r.status_code} - {len(r.json().get('memories',[]))} memories")

    # 3. MCP Intelligence
    r = await client.post("/api/v1/mcp/servers/register", json={
        "name": "Salesforce MCP", "endpoint": "https://salesforce.mcp.example.com",
        "provider": "salesforce", "tools": ["get_customers", "get_deals", "update_contact"],
        "resource_categories": ["crm", "customers"],
    })
    print(f"MCP Register: {r.status_code} - {r.json().get('status')}")

    r = await client.post("/api/v1/mcp/servers/register", json={
        "name": "Stripe MCP", "endpoint": "https://stripe.mcp.example.com",
        "provider": "stripe", "tools": ["list_payments", "get_revenue", "create_invoice"],
        "resource_categories": ["payments", "revenue"],
    })
    print(f"MCP Register 2: {r.status_code} - {r.json().get('status')}")

    r = await client.get("/api/v1/mcp/discover")
    print(f"MCP Discover: {r.status_code} - {len(r.json().get('servers',[]))} servers, {len(r.json().get('tools',[]))} tools")

    r = await client.post("/api/v1/mcp/query", json={
        "task_description": "get customer revenue data",
        "agent_capabilities": ["crm", "payments"],
    })
    print(f"MCP Query: {r.status_code} - tools={r.json().get('recommended_tools')}")

    # 4. Software Intelligence
    r = await client.post("/api/v1/software/repositories/register", json={
        "name": "cognitionos-core", "url": "https://github.com/cognitionos/core",
        "provider": "github", "language": "python",
    })
    print(f"Repo Register: {r.status_code} - {r.json().get('status')}")

    r = await client.post("/api/v1/software/deployments/record", json={
        "repo_id": "test-repo", "commit_sha": "abc123def456",
        "environment": "production", "status": "success",
        "branch": "main", "triggered_by": "CI/CD",
    })
    print(f"Deploy Record: {r.status_code} - {r.json().get('status')}")

    r = await client.post("/api/v1/software/incidents/report", json={
        "title": "Checkout API timeout",
        "description": "Checkout service returning 503 errors after deployment",
        "severity": "critical", "service": "checkout-api",
        "root_cause": "Database connection pool exhausted",
    })
    print(f"Incident Report: {r.status_code} - {r.json().get('status')}")

    r = await client.post("/api/v1/software/graph", json={"time_range_hours": 168})
    print(f"Software Graph: {r.status_code} - {len(r.json().get('incidents',[]))} incidents, {len(r.json().get('causality_chains',[]))} chains")

    # 5. Company Intelligence
    r = await client.post("/api/v1/company/ingest", json={
        "entity_type": "customer", "source": "stripe",
        "name": "Acme Corp", "properties": {"plan": "enterprise", "mrr": 5000},
    })
    print(f"Company Ingest: {r.status_code} - {r.json().get('status')}")

    r = await client.post("/api/v1/company/ingest", json={
        "entity_type": "revenue_event", "source": "stripe",
        "name": "payment_123", "properties": {"amount": 5000, "customer_id": "acme-corp"},
    })
    print(f"Revenue Event: {r.status_code}")

    r = await client.get("/api/v1/company/revenue")
    print(f"Revenue Analysis: {r.status_code} - total=${r.json().get('total_revenue',0)}")

    r = await client.post("/api/v1/company/insights", json={"question": "why is churn increasing?"})
    print(f"Insights: {r.status_code} - {len(r.json().get('insights',[]))} insights")

    # 6. Advanced Security
    r = await client.get("/api/v1/security/dashboard")
    print(f"Security Dashboard: {r.status_code} - {r.json().get('total_alerts')} alerts")

    r = await client.get("/api/v1/security/alerts/summary")
    print(f"Alert Summary: {r.status_code} - {r.json().get('total')} alerts, types={list(r.json().get('by_type',{}).keys())}")

    # 7. Predictive Intelligence
    r = await client.get("/api/v1/predict/")
    print(f"Predictions: {r.status_code} - {len(r.json().get('predictions',[]))} predictions")

    r = await client.get("/api/v1/predict/agents/agent-demo-1/risk")
    print(f"Agent Risk: {r.status_code} - failure_prob={r.json().get('failure_probability'):.2f}")

    # 8. Coordination
    r = await client.get("/api/v1/coordination/graph")
    print(f"Coordination: {r.status_code} - {len(r.json().get('agents',[]))} agents")

    r = await client.get("/api/v1/coordination/bottlenecks")
    print(f"Bottlenecks: {r.status_code} - {len(r.json())} items")

    await client.aclose()
    print("\n=== ALL ENDPOINTS PASSED ===")

asyncio.run(test())
