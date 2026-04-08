"""Subcellular location term to SwissBioPics element ID mapper.

Parses UniProt's subcell.txt controlled vocabulary to build a mapping
from human-readable location terms to SVG element IDs.
"""

from pathlib import Path

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.subcellular.mapper")


def load_subcell_mappings(subcell_path: str) -> MemoryCache:
    """Parse subcell.txt and build location -> SwissBioPics ID mapping.

    The subcell.txt file contains stanza-style entries with fields like:
        ID   Cytoplasm.
        AC   SL-0066
        ...

    Args:
        subcell_path: Path to subcell.txt.

    Returns:
        MemoryCache mapping location term -> SwissBioPics element ID.
    """
    cache = MemoryCache("subcell_map")
    path = Path(subcell_path)

    if not path.exists():
        logger.warning("subcell.txt not found: %s", path)
        return cache

    current_id = ""
    current_ac = ""

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip()
            if line.startswith("ID   "):
                current_id = line[5:].rstrip(".")
            elif line.startswith("AC   "):
                current_ac = line[5:].strip()
            elif line == "//" and current_id and current_ac:
                cache.put(current_id, current_ac)
                current_id = ""
                current_ac = ""

    logger.info("Loaded %d subcellular location mappings", cache.size)
    return cache


def update_subcellular(subcell_path: str) -> None:
    """Download the latest subcell.txt from UniProt."""
    import requests

    url = "https://ftp.uniprot.org/pub/databases/uniprot/current_release/knowledgebase/complete/docs/subcell.txt"
    path = Path(subcell_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Downloading subcell.txt from %s", url)
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    path.write_text(resp.text, encoding="utf-8")
    logger.info("Subcellular definitions update complete")
