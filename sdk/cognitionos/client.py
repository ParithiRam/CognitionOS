import httpx
import json
from typing import Optional
from datetime import datetime


class CognitionOSClient:
    def __init__(
        self,
        api_url: str = "http://localhost:8000",
        api_key: Optional[str] = None,
        timeout: float = 10.0,
    ):
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self.client = httpx.Client(
            timeout=timeout,
            headers={
                "Content-Type": "application/json",
                **({"Authorization": f"Bearer {api_key}"} if api_key else {}),
            },
        )

    def ingest_event(
        self,
        agent_id: str,
        event_type: str,
        event_data: dict,
        agent_name: Optional[str] = None,
        agent_type: Optional[str] = None,
        framework: Optional[str] = None,
        trace_id: Optional[str] = None,
        parent_event_id: Optional[str] = None,
        timestamp: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> dict:
        payload = {
            "agent_id": agent_id,
            "agent_name": agent_name,
            "agent_type": agent_type,
            "framework": framework,
            "event_type": event_type,
            "event_data": event_data,
            "trace_id": trace_id,
            "parent_event_id": parent_event_id,
            "timestamp": timestamp or datetime.utcnow().isoformat(),
            "metadata": metadata or {},
        }
        response = self.client.post(
            f"{self.api_url}/api/v1/events/ingest",
            json=payload,
        )
        response.raise_for_status()
        return response.json()

    def ingest_batch(self, events: list[dict]) -> dict:
        response = self.client.post(
            f"{self.api_url}/api/v1/events/ingest/batch",
            json={"events": events},
        )
        response.raise_for_status()
        return response.json()

    def get_agent(self, agent_id: str) -> dict:
        response = self.client.get(
            f"{self.api_url}/api/v1/agents/{agent_id}"
        )
        response.raise_for_status()
        return response.json()

    def get_agent_traces(
        self, agent_id: str, limit: int = 100
    ) -> dict:
        response = self.client.get(
            f"{self.api_url}/api/v1/agents/{agent_id}/traces",
            params={"limit": limit},
        )
        response.raise_for_status()
        return response.json()

    def query(self, query: str, agent_id: Optional[str] = None) -> dict:
        response = self.client.post(
            f"{self.api_url}/api/v1/query/",
            json={
                "query": query,
                "agent_id": agent_id,
                "time_range_hours": 24,
            },
        )
        response.raise_for_status()
        return response.json()

    def explore_graph(
        self,
        node_type: Optional[str] = None,
        agent_id: Optional[str] = None,
        limit: int = 50,
    ) -> dict:
        response = self.client.post(
            f"{self.api_url}/api/v1/graph/explore",
            json={
                "node_type": node_type,
                "agent_id": agent_id,
                "limit": limit,
                "offset": 0,
            },
        )
        response.raise_for_status()
        return response.json()

    def close(self):
        self.client.close()
