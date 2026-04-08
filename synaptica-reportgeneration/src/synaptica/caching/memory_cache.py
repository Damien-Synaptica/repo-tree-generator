"""In-memory cache for pre-loaded biological data.

Each annotation module uses this to store data loaded at initialization
time, enabling O(1) lookups per variant during batch processing.
"""

from synaptica.utils.logging import get_logger

logger = get_logger("cache.memory")


class MemoryCache:
    """A simple dictionary-backed in-memory cache with logging."""

    def __init__(self, name: str):
        self.name = name
        self._store: dict = {}

    def put(self, key, value) -> None:
        self._store[key] = value

    def get(self, key, default=None):
        return self._store.get(key, default)

    def contains(self, key) -> bool:
        return key in self._store

    def put_many(self, items: dict) -> None:
        self._store.update(items)
        logger.debug("Cache '%s': loaded %d items", self.name, len(items))

    def keys(self):
        return self._store.keys()

    def values(self):
        return self._store.values()

    def items(self):
        return self._store.items()

    @property
    def size(self) -> int:
        return len(self._store)

    def clear(self) -> None:
        self._store.clear()
        logger.debug("Cache '%s': cleared", self.name)

    def __contains__(self, key) -> bool:
        return key in self._store

    def __getitem__(self, key):
        return self._store[key]

    def __len__(self) -> int:
        return len(self._store)
