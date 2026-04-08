"""Human Phenotype Ontology OBO parser.

Downloads and parses the HPO hp.obo file, extracting term IDs and
names into a searchable lookup.
"""

from pathlib import Path

import pandas as pd

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.hpo.parser")


def parse_hpo_obo(hpo_path: str) -> MemoryCache:
    """Parse hp.obo and build an HPO term -> name cache.

    Args:
        hpo_path: Directory containing hp.obo and/or hp.csv.

    Returns:
        MemoryCache mapping HP:XXXXXXX -> term name.
    """
    cache = MemoryCache("hpo_terms")
    base = Path(hpo_path)

    # Try CSV first (pre-parsed)
    csv_path = base / "hp.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        for _, row in df.iterrows():
            cache.put(str(row.get("id", "")), str(row.get("name", "")))
        logger.info("Loaded %d HPO terms from hp.csv", cache.size)
        return cache

    # Fall back to OBO parsing
    obo_path = base / "hp.obo"
    if not obo_path.exists():
        logger.warning("HPO files not found in %s", base)
        return cache

    current_id = ""
    current_name = ""
    in_term = False

    with open(obo_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line == "[Term]":
                # Save previous term
                if current_id and current_name:
                    cache.put(current_id, current_name)
                current_id = ""
                current_name = ""
                in_term = True
            elif line == "" and in_term:
                if current_id and current_name:
                    cache.put(current_id, current_name)
                current_id = ""
                current_name = ""
                in_term = False
            elif in_term and line.startswith("id: "):
                current_id = line[4:].strip()
            elif in_term and line.startswith("name: "):
                current_name = line[6:].strip()

    # Save last term
    if current_id and current_name:
        cache.put(current_id, current_name)

    logger.info("Parsed %d HPO terms from hp.obo", cache.size)
    return cache


def update_hpo(hpo_path: str) -> None:
    """Download hp.obo from the HPO website and convert to CSV."""
    import requests

    base = Path(hpo_path)
    base.mkdir(parents=True, exist_ok=True)

    url = "https://raw.githubusercontent.com/obophenotype/human-phenotype-ontology/master/hp.obo"
    obo_path = base / "hp.obo"

    logger.info("Downloading HPO from %s", url)
    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    obo_path.write_text(resp.text, encoding="utf-8")

    # Parse and save as CSV for fast loading
    cache = parse_hpo_obo(hpo_path)
    rows = [{"id": k, "name": v} for k, v in cache.items()]
    df = pd.DataFrame(rows)
    csv_path = base / "hp.csv"
    df.to_csv(csv_path, index=False)
    logger.info("HPO update complete: %d terms saved to hp.csv", len(df))
