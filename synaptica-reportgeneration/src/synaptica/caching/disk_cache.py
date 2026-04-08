"""Disk-based cache for expensive intermediate results.

Stores computed results as JSON files in the data/indexes/ directory
so they can be reloaded across pipeline restarts without recomputation.
"""

import json
from pathlib import Path

from synaptica.utils.logging import get_logger

logger = get_logger("cache.disk")


class DiskCache:
    """File-system-backed cache using JSON serialization."""

    def __init__(self, cache_dir: str | Path):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, key: str) -> Path:
        safe_key = key.replace("/", "_").replace("\\", "_")
        return self.cache_dir / f"{safe_key}.json"

    def put(self, key: str, value) -> None:
        path = self._path(key)
        with open(path, "w") as f:
            json.dump(value, f)

    def get(self, key: str, default=None):
        path = self._path(key)
        if not path.exists():
            return default
        with open(path) as f:
            return json.load(f)

    def contains(self, key: str) -> bool:
        return self._path(key).exists()

    def delete(self, key: str) -> None:
        path = self._path(key)
        if path.exists():
            path.unlink()

    def clear(self) -> None:
        for f in self.cache_dir.glob("*.json"):
            f.unlink()
        logger.info("Disk cache cleared: %s", self.cache_dir)
