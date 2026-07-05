import asyncio, traceback, sys
from app.core.database import cognee_engine, neo4j_conn
from app.services.graph_service import graph_service
from app.models.graph import AgentEvent

async def test():
    await cognee_engine.initialize()
    await neo4j_conn.connect()

    event = AgentEvent(
        agent_id='test-agent',
        agent_name='Test Agent',
        event_type='prompt',
        event_data={'prompt': 'hello'},
        trace_id='trace-1',
    )

    try:
        result = await graph_service.store_event(event)
        print(f'OK: {result}', flush=True)
    except Exception as e:
        print(f'FAILED: {e}', flush=True)
        traceback.print_exc()

asyncio.run(test())
