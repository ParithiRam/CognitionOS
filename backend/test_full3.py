import subprocess, httpx, asyncio, time, sys, os

script_dir = os.path.dirname(os.path.abspath(__file__))
os.environ["NVIDIA_API_KEY"] = "test-key-123"
os.environ["COGNEE_LLM_MODEL"] = "meta/llama-3.1-8b-instruct"

proc = subprocess.Popen(
    ["venv/Scripts/python.exe", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8090", "--log-level", "warning"],
    cwd=script_dir,
    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    text=True
)

# Wait for startup
for i in range(20):
    time.sleep(1)
    poll = proc.poll()
    if poll is not None:
        print(f"Server exited with code {poll}")
        out, err = proc.communicate()
        if err: print(f"STDERR: {err[:500]}")
        break
    try:
        import urllib.request
        resp = urllib.request.urlopen("http://localhost:8090/health", timeout=2)
        if resp.status == 200:
            print("Server started!")
            break
    except Exception:
        continue
else:
    print("Server failed to start within 20s")
    proc.terminate()
    out, err = proc.communicate()
    if err: print(f"STDERR: {err[:1000]}")
    sys.exit(1)

async def test():
    client = httpx.AsyncClient(base_url="http://localhost:8090", timeout=10)
    r = await client.get("/health")
    print(f"Health: {r.status_code} - features={r.json()["features"]}")

    r = await client.get("/api/v1/dashboard/")
    d = r.json()
    print(f"Dashboard: {r.status_code} - agents={d["stats"]["total_agents"]}, events={d["stats"]["total_events"]}")

    r = await client.get("/api/v1/memory/health")
    print(f"Memory Health: {r.status_code} - total={r.json()["total_memories"]}")

    r = await client.post("/api/v1/mcp/servers/register", json={
        "name": "Salesforce MCP", "endpoint": "https://sf.example.com",
        "provider": "salesforce", "tools": ["get_customers", "get_deals"]
    })
    print(f"MCP Register: {r.status_code} - {r.json()["status"]}")

    r = await client.get("/api/v1/mcp/discover")
    print(f"MCP Discover: {r.status_code} - {len(r.json()["servers"])} servers")

    r = await client.post("/api/v1/software/incidents/report", json={
        "title": "API Outage", "description": "503 errors",
        "severity": "critical", "service": "api-gateway", "root_cause": "deploy regression"
    })
    print(f"Incident: {r.status_code} - {r.json()["status"]}")

    r = await client.post("/api/v1/company/ingest", json={
        "entity_type": "customer", "source": "stripe", "name": "Acme Corp", "properties": {"plan": "enterprise"}
    })
    print(f"Company Ingest: {r.status_code} - {r.json()["status"]}")

    r = await client.get("/api/v1/security/dashboard")
    print(f"Security: {r.status_code} - alerts={r.json()["total_alerts"]}")

    r = await client.get("/api/v1/predict/")
    p = r.json()
    print(f"Predictions: {r.status_code} - count={len(p["predictions"])}, agent_risks={len(p["agent_risks"])}")

    r = await client.get("/api/v1/coordination/graph")
    print(f"Coordination: {r.status_code} - agents={len(r.json()["agents"])}")

    r = await client.get("/api/v1/coordination/bottlenecks")
    print(f"Bottlenecks: {r.status_code} - count={len(r.json())}")

    await client.aclose()
    print("\n=== ALL ENTERPRISE MODULES VERIFIED ===")

try:
    asyncio.run(test())
finally:
    proc.terminate()
    proc.wait()
