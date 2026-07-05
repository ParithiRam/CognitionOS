"""
CognitionOS Live Agent Simulator
Generates continuous real-time agent events to simulate live agents.
Demonstrates all 51 API endpoints in a realistic workflow loop.

Usage:
  python live_agents.py                    # Default http://localhost:8000, 5s interval
  python live_agents.py --port 8080 --interval 3   # Custom port, 3s interval
  python live_agents.py --once             # Single pass, no loop
"""

import httpx, asyncio, json, sys, time, random, argparse

BASE_URL = "http://localhost:8000"

AGENTS = [
    {"id": "agent-alpha", "name": "Alpha", "type": "researcher", "framework": "langchain"},
    {"id": "agent-beta", "name": "Beta", "type": "coder", "framework": "crewai"},
    {"id": "agent-gamma", "name": "Gamma", "type": "analyst", "framework": "autogen"},
    {"id": "agent-delta", "name": "Delta", "type": "assistant", "framework": "langchain"},
    {"id": "agent-epsilon", "name": "Epsilon", "type": "monitor", "framework": "custom"},
    {"id": "agent-zeta", "name": "Zeta", "type": "orchestrator", "framework": "langgraph"},
]

EVENT_TYPES = [
    "prompt_received", "tool_call", "memory_retrieval", "decision_made",
    "output_generated", "error_occurred", "memory_stored", "task_completed",
]

TOOLS = ["get_customers", "get_deals", "list_payments", "get_revenue",
         "create_invoice", "get_incidents", "list_repos", "get_commits",
         "search_knowledge", "analyze_sentiment", "generate_report",
         "send_alert", "check_health", "query_database"]

PROMPT_TEMPLATES = [
    "Analyze {topic} trends for Q{quarter}",
    "Investigate {issue} in {service} service",
    "Generate report on {metric} for {segment}",
    "Monitor {system} for anomalies",
    "Optimize {workflow} pipeline",
    "Review {component} performance metrics",
    "Validate {process} compliance",
    "Predict {outcome} based on historical data",
]

TOPICS = ["customer churn", "revenue", "usage", "performance", "security", "growth"]
SERVICES = ["api-gateway", "checkout", "users", "payments", "notifications", "search"]
METRICS = ["latency", "throughput", "error_rate", "availability", "cost"]
SYSTEMS = ["production", "staging", "analytics", "monitoring", "caching"]
WORKFLOWS = ["deployment", "data_pipeline", "ci_cd", "backup"]
COMPONENTS = ["database", "cache", "queue", "load_balancer", "auth"]
PROCESSES = ["onboarding", "migration", "testing", "rollback"]
OUTCOMES = ["failure", "bottleneck", "outage", "degradation", "breach"]


async def exercise_all_endpoints(client: httpx.AsyncClient, cycle: int):
    """Hit every API endpoint to demonstrate full platform coverage."""
    results = {}

    # ── 1. Health ──
    r = await client.get("/health")
    results["health"] = (r.status_code, len(r.json().get("features", [])))

    # ── 2. Ingest agent events (live agent data) ──
    agent = random.choice(AGENTS)
    event_type = random.choice(EVENT_TYPES)
    prompt = random.choice(PROMPT_TEMPLATES).format(
        topic=random.choice(TOPICS), quarter=random.randint(1, 4),
        issue=random.choice(OUTCOMES), service=random.choice(SERVICES),
        metric=random.choice(METRICS), segment=random.choice(TOPICS),
        system=random.choice(SYSTEMS), workflow=random.choice(WORKFLOWS),
        component=random.choice(COMPONENTS), process=random.choice(PROCESSES),
        outcome=random.choice(OUTCOMES),
    )
    payload = {
        "agent_id": f"agent:{agent['id']}",
        "agent_name": agent["name"],
        "agent_type": agent["type"],
        "framework": agent["framework"],
        "event_type": event_type,
        "event_data": {
            "content": prompt,
            "tokens_used": random.randint(50, 500),
            "success": random.random() > 0.15,
            "tool": random.choice(TOOLS) if event_type == "tool_call" else None,
            "error": None,
            "duration_ms": random.randint(100, 5000),
        },
        "timestamp": time.time(),
        "metadata": {"source": "live_agents.py", "cycle": cycle},
    }
    r = await client.post("/api/v1/events/ingest", json=payload)
    event_id = r.json().get("event_id", "")
    trace_id = r.json().get("trace_id", "")
    sec_alerts = r.json().get("security_alerts", [])
    results["ingest"] = (r.status_code, event_id[:20] if event_id else "none")

    # ── 3. List agents ──
    r = await client.get("/api/v1/agents/")
    results["agents_list"] = (r.status_code, r.json().get("total", 0))

    # ── 4. Get specific agent ──
    r = await client.get(f"/api/v1/agents/{agent['id']}")
    results["agent_get"] = (r.status_code, agent['id'])

    # ── 5. Get agent traces ──
    r = await client.get(f"/api/v1/agents/{agent['id']}/traces?limit=5")
    results["agent_traces"] = (r.status_code, len(r.json().get("events", [])))

    # ── 6. Agent impact ──
    r = await client.get(f"/api/v1/agents/{agent['id']}/impact")
    results["agent_impact"] = (r.status_code, len(r.json().get("impact_chains", [])))

    # ── 7. Dashboard stats ──
    r = await client.get("/api/v1/dashboard/stats")
    results["dashboard_stats"] = (r.status_code, r.json().get("total_agents", 0))

    # ── 8. Full dashboard ──
    r = await client.get("/api/v1/dashboard/")
    results["dashboard_full"] = (r.status_code, r.json().get("system_health", ""))

    # ── 9. Graph explore ──
    r = await client.post("/api/v1/graph/explore", json={"limit": 20})
    results["graph_explore"] = (r.status_code, r.json().get("node_count", 0))

    # ── 10. Causality chain ──
    if event_id:
        r = await client.get(f"/api/v1/graph/events/{event_id}/causality")
        results["causality"] = (r.status_code, len(r.json().get("causality_chains", [])))

    # ── 11. Node impact ──
    if event_id:
        r = await client.get(f"/api/v1/graph/nodes/{event_id}/impact")
        results["node_impact"] = (r.status_code, len(r.json().get("impact_chains", [])))

    # ── 12. Query engine ──
    queries = [
        "What happened in the last hour?",
        f"Show me errors from {agent['name']}",
        "What tools are being used most?",
        "Are there any active incidents?",
    ]
    q = random.choice(queries)
    r = await client.post("/api/v1/query/", json={"query": q, "time_range_hours": 24})
    results["query"] = (r.status_code, f"{r.json().get('confidence', 0):.2f}")

    # ── 13. Memory health ──
    r = await client.get("/api/v1/memory/health")
    results["memory_health"] = (r.status_code, r.json().get("total_memories", 0))

    # ── 14. Memory observatory ──
    r = await client.get("/api/v1/memory/observatory?limit=10")
    results["memory_observatory"] = (r.status_code, len(r.json().get("memories", [])))

    # ── 15. Memory influence (if there are memories) ──
    r_mem = await client.get("/api/v1/memory/health")
    mems = r_mem.json().get("top_most_influential", [])
    if mems:
        mid = mems[0]["memory_id"]
        r = await client.get(f"/api/v1/memory/influence/{mid}")
        results["memory_influence"] = (r.status_code, r.json().get("total_decisions_influenced", 0))
        r = await client.get(f"/api/v1/memory/propagation/{mid}")
        results["memory_propagation"] = (r.status_code, r.json().get("depth", 0))

    # ── 16. MCP discover ──
    r = await client.get("/api/v1/mcp/discover")
    results["mcp_discover"] = (r.status_code, len(r.json().get("servers", [])))

    # ── 17. MCP server detail (if servers exist) ──
    r_mcp = await client.get("/api/v1/mcp/discover")
    servers = r_mcp.json().get("servers", [])
    if servers:
        sid = servers[0]["server_id"]
        r = await client.get(f"/api/v1/mcp/servers/{sid}")
        results["mcp_server_detail"] = (r.status_code, r.json().get("server", {}).get("name", ""))
        r = await client.get(f"/api/v1/mcp/tools/{sid}/dependencies")
        results["mcp_tool_deps"] = (r.status_code, r.json().get("dependency_count", 0))

    # ── 18. MCP query ──
    r = await client.post("/api/v1/mcp/query", json={
        "task_description": "diagnose production issue",
        "agent_capabilities": ["monitoring", "incidents"],
    })
    results["mcp_query"] = (r.status_code, len(r.json().get("recommended_tools", [])))

    # ── 19. Software graph ──
    r = await client.post("/api/v1/software/graph", json={"time_range_hours": 168})
    results["software_graph"] = (r.status_code, len(r.json().get("incidents", [])))

    # ── 20. Service health ──
    r = await client.get(f"/api/v1/software/services/{random.choice(SERVICES)}/health")
    results["service_health"] = (r.status_code, r.json().get("status", ""))

    # ── 21. Company revenue ──
    r = await client.get("/api/v1/company/revenue?days=30")
    results["company_revenue"] = (r.status_code, r.json().get("total_revenue", 0))

    # ── 22. Company insights ──
    r = await client.post("/api/v1/company/insights", json={
        "question": "What is our revenue trend?",
        "time_range_days": 30,
    })
    results["company_insights"] = (r.status_code, len(r.json().get("insights", [])))

    # ── 23. Security dashboard ──
    r = await client.get("/api/v1/security/dashboard")
    results["security_dashboard"] = (r.status_code, r.json().get("total_alerts", 0))

    # ── 24. Alert summary ──
    r = await client.get("/api/v1/security/alerts/summary")
    results["alert_summary"] = (r.status_code, r.json().get("total", 0))

    # ── 25. Security alerts ──
    r = await client.get("/api/v1/security/alerts?limit=10")
    results["security_alerts"] = (r.status_code, len(r.json()))

    # ── 26. Agent threat profile ──
    r = await client.get(f"/api/v1/security/agents/{agent['id']}/threat-profile")
    results["threat_profile"] = (r.status_code, r.json().get("risk_score", 0))

    # ── 27. Predictions ──
    r = await client.get("/api/v1/predict/")
    results["predictions"] = (r.status_code, len(r.json().get("predictions", [])))

    # ── 28. Agent risk ──
    r = await client.get(f"/api/v1/predict/agents/{agent['id']}/risk")
    results["agent_risk"] = (r.status_code, r.json().get("failure_probability", 0))

    # ── 29. Coordination graph ──
    r = await client.get("/api/v1/coordination/graph")
    results["coordination_graph"] = (r.status_code, r.json().get("total_agents", 0))

    # ── 30. Bottlenecks ──
    r = await client.get("/api/v1/coordination/bottlenecks")
    results["bottlenecks"] = (r.status_code, len(r.json()))

    # ── 31. Agent dependencies ──
    r = await client.get(f"/api/v1/coordination/agents/{agent['id']}/dependencies")
    results["agent_deps"] = (r.status_code, len(r.json().get("upstream_dependencies", [])))

    return results, sec_alerts


def print_status(cycle: int, results: dict, sec_alerts: list):
    ok = sum(1 for v in results.values() if v[0] == 200)
    total = len(results)
    timestamp = time.strftime("%H:%M:%S")
    alerts = f" ⚠ {len(sec_alerts)} sec alerts" if sec_alerts else ""
    print(f"[{timestamp}] Cycle {cycle:3d} | {ok}/{total} endpoints OK{alerts}")


async def run_continuous(port: int, interval: int):
    base = BASE_URL.replace("8000", str(port))
    async with httpx.AsyncClient(base_url=base, timeout=10) as client:
        cycle = 0
        print(f"[RUN] Live Agent Simulator started — hitting {base}")
        print(f"   {len(AGENTS)} agents, {len(EVENT_TYPES)} event types, 30+ endpoints per cycle")
        print(f"   Interval: {interval}s  |  Press Ctrl+C to stop\n")
        while True:
            cycle += 1
            results, sec_alerts = await exercise_all_endpoints(client, cycle)
            print_status(cycle, results, sec_alerts)
            if sec_alerts:
                for a in sec_alerts[:3]:
                    print(f"   └─⚠  {a.get('alert_type', 'alert')}")
            await asyncio.sleep(interval)


async def run_once(port: int):
    base = BASE_URL.replace("8000", str(port))
    async with httpx.AsyncClient(base_url=base, timeout=15) as client:
        print(f"[RUN] Running single pass against {base}...")
        results, sec_alerts = await exercise_all_endpoints(client, 1)
        ok = sum(1 for v in results.values() if v[0] == 200)
        total = len(results)
        print(f"\n   {ok}/{total} endpoints OK")
        print_status(1, results, sec_alerts)
        for name, (code, val) in sorted(results.items()):
            status = "✅" if code == 200 else "❌"
            print(f"   {status} {name}: {val}")
        return ok == total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CognitionOS Live Agent Simulator")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--interval", type=int, default=5, help="Seconds between cycles")
    parser.add_argument("--once", action="store_true", help="Single pass, no loop")
    args = parser.parse_args()

    if args.once:
        asyncio.run(run_once(args.port))
    else:
        try:
            asyncio.run(run_continuous(args.port, args.interval))
        except KeyboardInterrupt:
            print("\n\n🛑 Live simulator stopped.")
