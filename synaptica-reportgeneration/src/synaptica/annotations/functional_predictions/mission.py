"""MissION GOF inference prediction loader.

Reads the MissION CSV containing GOF probability predictions.
Values < 0.5 indicate LOF; values > 0.5 indicate GOF.
"""

import re
from pathlib import Path
from functools import cache
import pandas as pd

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.functional.mission")

VARID_PATTERN = re.compile(r"^(\w+)_([A-Z])_(\d+)_([A-Z])$")

@cache
def load_mission_predictions(csv_path: str):
    df = pd.read_csv(csv_path)
    lookup = df.set_index('VarID')['prob.gof'].to_dict()
    logger.info("Loaded %d MissION predictions", len(lookup))
    return lookup

def load_mission_predictions2(csv_path: str) -> MemoryCache:
    """Load MissION predictions from CSV.

    Args:
        csv_path: Path to 3B_BF_GO_inference_predictions.csv.

    Returns:
        MemoryCache keyed by (gene, aa_change).
    """
    cache = MemoryCache("mission")
    path = Path(csv_path)

    if not path.exists():
        logger.warning("MissION predictions not found: %s", path)
        return cache

    df = pd.read_csv(path)

    if "VarID" in df.columns:
        for _, row in df.iterrows():
            varid = row["VarID"]
            if not isinstance(varid, str):
                continue
            match = VARID_PATTERN.match(varid)
            if match:
                gene, ref_aa, pos, alt_aa = match.groups()
                aa_change = f"{ref_aa}{pos}{alt_aa}"
                key = (gene, aa_change)
                cache.put(
                    key,
                    {
                        "gof_probability": float(row.get("prob.gof", row.get("prediction", 0))),
                    },
                )
    else:
        for _, row in df.iterrows():
            gene = str(row.get("gene", ""))
            aa_change = str(row.get("aa_change", row.get("amino_acid_change", "")))
            key = (gene, aa_change)
            cache.put(
                key,
                {
                    "gof_probability": float(row.get("gof_probability", row.get("prediction", 0))),
                },
            )

    logger.info("Loaded %d MissION predictions", cache.size)
    return cache
