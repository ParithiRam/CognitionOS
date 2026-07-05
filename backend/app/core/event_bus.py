import asyncio
import json
import structlog
from typing import Callable, Awaitable
from collections import defaultdict

logger = structlog.get_logger(__name__)


class InMemoryEventBus:
    def __init__(self):
        self._topics: dict[str, list[asyncio.Queue]] = defaultdict(list)
        self._handlers: dict[str, list[Callable[[str, dict], Awaitable[None]]]] = defaultdict(list)
        self._running = False

    def connect(self):
        self._running = True
        logger.info("in-memory event bus started")

    async def publish(self, topic: str, key: str, value: dict):
        if not self._running:
            return
        message = {"key": key, "value": value}
        for queue in self._topics[topic]:
            await queue.put(message)
        for handler in self._handlers[topic]:
            try:
                await handler(key, value)
            except Exception as e:
                logger.warning("event handler failed", topic=topic, error=str(e))

    def subscribe(self, topic: str, handler: Callable[[str, dict], Awaitable[None]]):
        self._handlers[topic].append(handler)
        logger.info("subscribed to topic", topic=topic)

    async def consume(self, topic: str) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        self._topics[topic].append(queue)
        return queue

    def close(self):
        self._running = False
        self._topics.clear()
        self._handlers.clear()
        logger.info("in-memory event bus stopped")


event_bus = InMemoryEventBus()
