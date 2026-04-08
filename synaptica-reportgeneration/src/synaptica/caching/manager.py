"""Cache manager coordinating memory and disk caches.

Provides a unified interface for annotation modules to register
and access their caches.
"""

from pathlib import Path

from synaptica.caching.disk_cache import DiskCache
from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("cache.manager")


class CacheManager:
    """Central manager for all pipeline caches."""

    def __init__(self, indexes_dir: str | Path = "data/indexes"):
        self._memory_caches: dict[str, MemoryCache] = {}
        self._disk_cache = DiskCache(indexes_dir)

    def get_memory_cache(self, name: str) -> MemoryCache:
        """Get or create a named in-memory cache."""
        if name not in self._memory_caches:
            self._memory_caches[name] = MemoryCache(name)
        return self._memory_caches[name]

    @property
    def disk(self) -> DiskCache:
        """Access the shared disk cache."""
        return self._disk_cache

    def stats(self) -> dict:
        """Return cache statistics."""
        return {name: {"size": cache.size} for name, cache in self._memory_caches.items()}

    def clear_all(self) -> None:
        """Clear all memory and disk caches."""
        for cache in self._memory_caches.values():
            cache.clear()
        self._disk_cache.clear()
        logger.info("All caches cleared")
