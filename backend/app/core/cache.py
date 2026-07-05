import time
import json
import structlog
from typing import Optional

logger = structlog.get_logger(__name__)


class InMemoryCache:
    def __init__(self):
        self._store: dict[str, tuple[str, float]] = {}
        self._connected = False

    async def connect(self):
        self._connected = True
        logger.info("in-memory cache started")

    async def ping(self):
        return self._connected

    async def get(self, key: str) -> Optional[str]:
        if key not in self._store:
            return None
        value, expiry = self._store[key]
        if expiry > 0 and time.time() > expiry:
            del self._store[key]
            return None
        return value

    async def set(self, key: str, value: str):
        self._store[key] = (value, 0)

    async def setex(self, key: str, seconds: int, value: str):
        self._store[key] = (value, time.time() + seconds)

    async def delete(self, key: str):
        self._store.pop(key, None)

    async def close(self):
        self._store.clear()
        self._connected = False
        logger.info("in-memory cache stopped")


cache = InMemoryCache()
