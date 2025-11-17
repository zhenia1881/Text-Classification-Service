"""Cache implementation for text classification results."""

import hashlib
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class TextCache:
    """In-memory cache for text classification results using LRU strategy."""

    def __init__(self, max_size: int = 1000):
        self._cache: Dict[str, tuple] = {}
        self.max_size = max_size

    def _get_cache_key(self, text: str) -> str:
        """Generate a cache key from text."""
        return hashlib.md5(text.encode('utf-8')).hexdigest()

    def get(self, text: str) -> Optional[list]:
        """Retrieve result from cache if available."""
        cache_key = self._get_cache_key(text)
        if cache_key in self._cache:
            logger.info(f"Cache hit for text: {text[:50]}...")
            return self._cache[cache_key]
        logger.info(f"Cache miss for text: {text[:50]}...")
        return None

    def set(self, text: str, result: list) -> None:
        """Store result in cache."""
        cache_key = self._get_cache_key(text)
        # Simple LRU: remove oldest if cache is full
        if len(self._cache) >= self.max_size and cache_key not in self._cache:
            # Remove the first (oldest) item
            oldest_key = next(iter(self._cache))
            del self._cache[oldest_key]
            logger.debug(f"Cache evicted oldest entry (cache size: {self.max_size})")

        self._cache[cache_key] = result
        logger.debug(f"Stored in cache: {cache_key}")

    def size(self) -> int:
        """Get current cache size."""
        return len(self._cache)

    def clear(self) -> None:
        """Clear all cache entries."""
        self._cache.clear()


# Shared cache instance
# This will be initialized in main.py or can be imported directly by routers
_shared_cache: Optional[TextCache] = None


def get_shared_cache() -> TextCache:
    """Get or create the shared cache instance."""
    global _shared_cache
    if _shared_cache is None:
        from app.config import settings
        _shared_cache = TextCache(max_size=settings.cache_size)
    return _shared_cache