import functools
import inspect
from typing import Optional, Callable, Any
from .client import CognitionOSClient
from .tracer import AgentTracer


def instrument_agent(
    api_url: str = "http://localhost:8000",
    agent_id: Optional[str] = None,
    agent_name: Optional[str] = None,
    framework: Optional[str] = None,
):
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            resolved_id = agent_id or func.__name__
            resolved_name = agent_name or func.__name__
            client = CognitionOSClient(api_url=api_url)
            tracer = AgentTracer(
                client=client,
                agent_id=resolved_id,
                agent_name=resolved_name,
                framework=framework or "decorator",
            )

            sig = inspect.signature(func)
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            user_data = {
                k: str(v)[:200]
                for k, v in bound.arguments.items()
                if k != "self"
            }

            with tracer.trace("agent_execution", {"args": user_data}):
                result = func(*args, **kwargs)

            with tracer.trace_output(
                {"output": str(result)[:500]}
            ):
                pass

            client.close()
            return result

        return wrapper

    return decorator


def instrument_tool_call(
    tool_name: Optional[str] = None,
    api_url: str = "http://localhost:8000",
):
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            resolved_name = tool_name or func.__name__
            client = CognitionOSClient(api_url=api_url)
            tracer = AgentTracer(
                client=client,
                agent_id=f"tool:{resolved_name}",
                agent_name=resolved_name,
                agent_type="tool",
                framework="tool-decorator",
            )

            sig = inspect.signature(func)
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            input_data = {
                k: str(v)[:200]
                for k, v in bound.arguments.items()
                if k != "self"
            }

            with tracer.trace_tool_call(
                tool_name=resolved_name,
                input_data=input_data,
            ):
                result = func(*args, **kwargs)

            client.close()
            return result

        return wrapper

    return decorator
