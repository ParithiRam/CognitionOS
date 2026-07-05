import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "CognitionOS"


@pytest.mark.asyncio
async def test_ingest_event(client: AsyncClient):
    payload = {
        "agent_id": "test-agent-001",
        "agent_name": "Test Agent",
        "agent_type": "test",
        "framework": "pytest",
        "event_type": "prompt",
        "event_data": {"prompt": "Test prompt"},
        "trace_id": "trace-001",
    }
    response = await client.post("/api/v1/events/ingest", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "event_id" in data


@pytest.mark.asyncio
async def test_query_no_data(client: AsyncClient):
    response = await client.post(
        "/api/v1/query/",
        json={"query": "Why did the agent fail?", "time_range_hours": 24},
    )
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
