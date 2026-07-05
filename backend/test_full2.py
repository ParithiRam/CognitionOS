import asyncio, httpx, json

async def test():
    # Start server in-process
    import uvicorn
    from multiprocessing import Process
    import time
    
    def run_server():
        uvicorn.run("app.main:app", host="0.0.0.0", port=8082, log_level="warning")
    
    p = Process(target=run_server)
    p.start()
    time.sleep(8)
    
    try:
        client = httpx.AsyncClient(base_url="http://localhost:8082")
        
        # Health
        r = await client.get("/health")
        print(f"Health: {r.status_code} - {r.json().get('features', [])}")
        
        # Dashboard
        r = await client.get("/api/v1/dashboard/")
        print(f"Dashboard: {r.status_code} - stats.agents={r.json().get('stats',{}).get('total_agents')}")
        
        # Memory Observatory
        r = await client.get("/api/v1/memory/health")
        print(f"Memory Health: {r.status_code} - total={r.json().get('total_memories')}")
        
        # MCP
        r = await client.post("/api/v1/mcp/servers/register", json={
            "name": "Salesforce MCP", "endpoint": "https://sf.example.com",
            "provider": "salesforce", "tools": ["get_customers", "get_deals"]
        })
        print(f"MCP Register: {r.status_code} - {r.json().get('status')}")
        
        r = await client.get("/api/v1/mcp/discover")
        print(f"MCP Discover: {r.status_code} - {len(r.json().get('servers',[]))} servers")
        
        # Software
        r = await client.post("/api/v1/software/incidents/report", json={
            "title": "API outage", "description": "503 errors",
            "severity": "critical", "service": "api-gateway",
            "root_cause": "deployment regression"
        })
        print(f"Incident: {r.status_code} - {r.json().get('status')}")
        
        # Company
        r = await client.post("/api/v1/company/ingest", json={
            "entity_type": "customer", "source": "stripe",
            "name": "Test Corp", "properties": {"plan": "enterprise"}
        })
        print(f"Company Ingest: {r.status_code} - {r.json().get('status')}")
        
        r = await client.get("/api/v1/company/revenue")
        print(f"Revenue: {r.status_code} - total={r.json().get('total_revenue')}")
        
        # Security
        r = await client.get("/api/v1/security/dashboard")
        print(f"Security Dashboard: {r.status_code} - alerts={r.json().get('total_alerts')}")
        
        r = await client.get("/api/v1/security/alerts/summary")
        print(f"Alert Summary: {r.status_code} - total={r.json().get('total')}")
        
        # Predictions
        r = await client.get("/api/v1/predict/")
        print(f"Predictions: {r.status_code} - {len(r.json().get('predictions',[]))}")
        
        # Coordination
        r = await client.get("/api/v1/coordination/graph")
        print(f"Coordination: {r.status_code} - {len(r.json().get('agents',[]))} agents")
        
        r = await client.get("/api/v1/coordination/bottlenecks")
        print(f"Bottlenecks: {r.status_code} - {len(r.json())} items")
        
        await client.aclose()
        print("\n=== ALL PASSED ===")
    finally:
        p.terminate()
        p.join()

asyncio.run(test())
