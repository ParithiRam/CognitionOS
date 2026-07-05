from app.core.event_bus import event_bus
from app.config import settings
import structlog

logger = structlog.get_logger(__name__)


class EventProducer:
    def __init__(self):
        self._connected = False

    def connect(self):
        event_bus.connect()
        self._connected = True
        logger.info("event producer connected (in-memory)")

    def send(self, topic: str, key: str, value: dict):
        if not self._connected:
            return
        import asyncio
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.ensure_future(event_bus.publish(topic, key, value))
        except RuntimeError:
            pass

    def close(self):
        event_bus.close()
        self._connected = False
        logger.info("event producer closed")


class EventConsumer:
    def __init__(self, topic: str, handler):
        self.topic = topic
        self.handler = handler
        self._running = False

    def connect(self):
        event_bus.subscribe(self.topic, self.handler)
        self._running = True
        logger.info("event consumer connected (in-memory)", topic=self.topic)

    async def consume(self):
        queue = await event_bus.consume(self.topic)
        while self._running:
            message = await queue.get()
            await self.handler(message["key"], message["value"])

    def close(self):
        self._running = False


producer = EventProducer()
