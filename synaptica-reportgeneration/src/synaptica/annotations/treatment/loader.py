"""Treatment dataset loader.

Reads the Synaptica treatment history CSV and builds an in-memory
lookup keyed by (gene, position, ref_aa, alt_aa).
"""

from pathlib import Path

import pandas as pd

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.treatment.loader")


def load_treatment_data(treatment_path: str) -> MemoryCache:
    """Load the treatment dataset CSV into a MemoryCache.

    Args:
        treatment_path: Path to SynapticaTreatmentDataset.csv.

    Returns:
        MemoryCache keyed by (gene, position, ref_aa, alt_aa).
    """
    cache = MemoryCache("treatment")
    path = Path(treatment_path)

    if not path.exists():
        logger.warning("Treatment dataset not found: %s", path)
        return cache

    df = pd.read_csv(
        path,
        sep=None,  # Try to auto-detect the separator (comma vs tab)
        engine="python",  # Use the more flexible python engine
        on_bad_lines="warn",  # Skip the bad lines and just give a warning
    )

    # Filter to missense variants only
    if "variant_type" in df.columns:
        df = df[df["variant_type"] == "missense"]

    for _, row in df.iterrows():
        key = (
            str(row.get("gene", "")),
            int(row.get("position", 0)),
            str(row.get("ref_aa", "")),
            str(row.get("alt_aa", "")),
        )
        existing = cache.get(key, [])
        existing.append(
            {
                "treatment": row.get("treatment", ""),
                "effectiveness": row.get("effectiveness", ""),
                "clinical_outcome": row.get("clinical_outcome", ""),
                "pmid": str(row.get("pmid", "")),
            }
        )
        cache.put(key, existing)

    logger.info("Loaded %d treatment entries", cache.size)
    return cache
