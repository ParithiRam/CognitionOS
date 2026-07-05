import uuid
import time
from contextlib import contextmanager
from typing import Optional, Generator, Any
from datetime import datetime
from .client import CognitionOSClient


class AgentTracer:
    def __init__(
        self,
        client: CognitionOSClient,
        agent_id: str,
        agent_name: Optional[str] = None,
        agent_type: Optional[str] = None,
        framework: Optional[str] = None,
    ):
        self.client = client
        self.agent_id = agent_id
        self.agent_name = agent_name or agent_id
        self.agent_type = agent_type or "generic"
        self.framework = framework or "custom"
        self.trace_id = str(uuid.uuid4())
        self.current_parent_id: Optional[str] = None
        self.event_stack: list[str] = []

    @contextmanager
    def trace(
        self, event_type: str, event_data: dict, **kwargs
    ) -> Generator[None, Any, None]:
        parent_id = (
            self.event_stack[-1] if self.event_stack else None
        )
        event_id = str(uuid.uuid4())
        start = time.time()

        try:
            yield
            duration = (time.time() - start) * 1000
            event_data["duration_ms"] = duration
            event_data["status"] = "success"
        except Exception as e:
            duration = (time.time() - start) * 1000
            event_data["duration_ms"] = duration
            event_data["status"] = "error"
            event_data["error"] = str(e)
            raise
        finally:
            self._send_event(event_type, event_data, event_id, parent_id)

    def _send_event(
        self,
        event_type: str,
        event_data: dict,
        event_id: str,
        parent_id: Optional[str] = None,
    ):
        try:
            self.client.ingest_event(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                agent_type=self.agent_type,
                framework=self.framework,
                event_type=event_type,
                event_data=event_data,
                trace_id=self.trace_id,
                parent_event_id=parent_id,
            )
        except Exception:
            pass

    def trace_prompt(self, prompt: str, **kwargs):
        return self.trace(
            "prompt",
            {"prompt": prompt[:1000], **kwargs},
        )

    def trace_memory_retrieval(self, memory_id: str, content: str, **kwargs):
        return self.trace(
            "memory_retrieval",
            {"memory_id": memory_id, "content": content[:500], **kwargs},
        )

    def trace_memory_storage(self, memory_id: str, content: str, **kwargs):
        return self.trace(
            "memory_storage",
            {"memory_id": memory_id, "content": content[:500], **kwargs},
        )

    def trace_tool_call(self, tool_name: str, input_data: dict, output_data: dict = None, **kwargs):
        return self.trace(
            "tool_call",
            {
                "tool_name": tool_name,
                "input": input_data,
                "output": output_data,
                **kwargs,
            },
        )

    def trace_decision(self, decision: str, reasoning: str = None, **kwargs):
        return self.trace(
            "decision",
            {"decision": decision, "reasoning": reasoning, **kwargs},
        )

    def trace_output(self, output: str, **kwargs):
        return self.trace(
            "output",
            {"output": output[:1000], **kwargs},
        )

    def trace_error(self, error: str, **kwargs):
        return self.trace(
            "error",
            {"error": error, **kwargs},
        )


@contextmanager
def trace_agent(
    api_url: str = "http://localhost:8000",
    agent_id: Optional[str] = None,
    agent_name: Optional[str] = None,
    **kwargs,
) -> Generator[AgentTracer, Any, None]:
    client = CognitionOSClient(api_url=api_url)
    tracer = AgentTracer(
        client=client,
        agent_id=agent_id or str(uuid.uuid4()),
        agent_name=agent_name,
        **kwargs,
    )
    try:
        yield tracer
    finally:
        client.close()
