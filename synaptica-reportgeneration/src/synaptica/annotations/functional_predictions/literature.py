"""Literature-based functional studies loader.

Reads the curated TSV of published electrophysiology and functional
studies providing LOF/GOF/neutral classifications for specific variants.
"""

from pathlib import Path

import pandas as pd

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.functional.literature")


def load_literature_annotations(tsv_path: str) -> MemoryCache:
    """Load literature-based functional annotations from TSV.

    Args:
        tsv_path: Path to FunctionalStudies_Synaptica.tsv.

    Returns:
        MemoryCache keyed by (gene, position, ref_aa, alt_aa).
    """
    cache = MemoryCache("functional_literature")
    path = Path(tsv_path)

    if not path.exists():
        logger.warning("Functional literature file not found: %s", path)
        return cache

    df = pd.read_csv(path, sep="\t")

    for _, row in df.iterrows():
        key = (
            str(row.get("gene", "")),
            int(row.get("position", 0)),
            str(row.get("ref_aa", "")),
            str(row.get("alt_aa", "")),
        )
        pmids_raw = row.get("pmids", row.get("PMID", ""))
        pmids = [p.strip() for p in str(pmids_raw).split(",") if p.strip()]

        cache.put(key, {
            "net_change": str(row.get("net_change", row.get("functional_effect", ""))),
            "pmids": pmids,
        })

    logger.info("Loaded %d literature functional annotations", cache.size)
    return cache
