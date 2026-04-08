"""Brain expression data access.

Provides gene-level brain region and cell-type expression lookups
from the cached Siletti single-nuclei data.
"""

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.expression.brain")


def get_brain_expression(cache: MemoryCache, gene: str) -> dict:
    """Get brain expression data for a gene.

    Args:
        cache: Pre-loaded brain expression cache.
        gene: Gene symbol.

    Returns:
        Dict with 'region_data' and 'cell_type_data' sub-dicts.
    """
    data = cache.get(gene, {})
    return {
        "region_data": data.get("region_data", {}),
        "cell_type_data": data.get("cell_type_data", {}),
    }
