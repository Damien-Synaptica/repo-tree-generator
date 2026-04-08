"""VEP data cache.

Loads the combined VEP output CSV at startup into an in-memory
dictionary for O(1) per-variant lookups.
"""

from pathlib import Path

from synaptica.annotations.vep.parser import parse_vep_combined_csv
from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.vep.cache")


def load_vep_cache(vep_path: str) -> MemoryCache:
    """Load the combined VEP output into a MemoryCache.

    Args:
        vep_path: VEP directory containing combined output CSV.

    Returns:
        MemoryCache keyed by variant ID.
    """
    cache = MemoryCache("vep")
    csv_path = Path(vep_path) / "combined_vep_output_across_splits.csv"

    if not csv_path.exists():
        logger.warning("Combined VEP output not found: %s", csv_path)
        return cache

    data = parse_vep_combined_csv(str(csv_path))
    cache.put_many(data)

    logger.info("VEP cache loaded: %d variants", cache.size)
    return cache
