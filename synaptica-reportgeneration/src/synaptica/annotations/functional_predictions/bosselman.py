"""Bosselman Multi-Task Learning (MLT) prediction loader.

Reads the Bosselman parquet file containing LOF/GOF probabilities
for each variant.
"""

import re
from pathlib import Path
from functools import cache
import pandas as pd

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.functional.bosselman")

VARID_PATTERN = re.compile(r"^(\w+)_([A-Z])_(\d+)_([A-Z])$")


@cache
def load_bosselman_predictions(parquet_path: str):
    df = pd.read_parquet(parquet_path)
    lookup = df.set_index('VarID')['p'].to_dict()
    logger.info("Loaded %d Bosselman MLT predictions", len(lookup))
    return lookup

def load_bosselman_predictions2(parquet_path: str) -> MemoryCache:
    """Load Bosselman MLT predictions from parquet.

    Args:
        parquet_path: Path to bosselman_mlt_predictions.parquet.

    Returns:
        MemoryCache keyed by (gene, position, ref_aa, alt_aa).
    """
    cache = MemoryCache("bosselman")
    path = Path(parquet_path)

    if not path.exists():
        logger.warning("Bosselman predictions not found: %s", path)
        return cache

    df = pd.read_parquet(path)

    if "VarID" in df.columns:
        for _, row in df.iterrows():
            varid = row["VarID"]
            if not isinstance(varid, str):
                continue
            match = VARID_PATTERN.match(varid)
            if match:
                gene, ref_aa, pos, alt_aa = match.groups()
                position = int(pos)
                cache.put(
                    (gene, position, ref_aa, alt_aa),
                    {"lof_prob": row["p"], "gof_prob": row["p"]},
                )
    else:
        for col, default in [
            ("gene", ""),
            ("position", 0),
            ("ref_aa", ""),
            ("alt_aa", ""),
            ("lof_probability", 0.0),
            ("gof_probability", 0.0),
        ]:
            if col not in df.columns:
                df[col] = default

        for _, row in df.iterrows():
            cache.put(
                (row["gene"], int(row["position"]), row["ref_aa"], row["alt_aa"]),
                {"lof_prob": row["lof_probability"], "gof_prob": row["gof_probability"]},
            )

    logger.info("Loaded %d Bosselman MLT predictions", cache.size)
    return cache
