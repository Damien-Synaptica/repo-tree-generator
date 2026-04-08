"""Tissue expression data access.

Provides gene-level tissue expression lookups from the cached
HPA consensus data.
"""

import pandas as pd

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.expression.tissue")

def get_tissue_expression_new(gene: str, df: pd.DataFrame) -> dict[str, float]:
    """ Don't preload all tissues into memory """
    groups = df.groupby("Gene name")
    sub = groups.get_group(gene.upper())
    tissue_data = sub.set_index('Tissue')['nTPM'].to_dict()
    return tissue_data

def get_tissue_expression(cache: MemoryCache, gene: str) -> dict[str, float]:
    """Get tissue expression data for a gene.

    Args:
        cache: Pre-loaded tissue expression cache.
        gene: Gene symbol.

    Returns:
        Dict of tissue_name -> nTPM value.
    """
    return cache.get(gene, {})
