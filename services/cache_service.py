import time
from config import Config


class CacheService:
    def __init__(self):
        self._cache = None

    def get(self):
        if self._cache is None:
            return None

        elapsed = time.time() - self._cache["timestamp"]

        if elapsed < Config.CACHE_TTL_SECONDS:
            return self._cache["data"]

        return None

    def set(self, data):
        self._cache = {
            "timestamp": time.time(),
            "data": data
        }
