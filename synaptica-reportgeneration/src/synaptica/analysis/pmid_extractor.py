"""Extract all PubMed IDs referenced across annotation outputs."""

import re
from pathlib import Path

from synaptica.utils.file_io import read_json
from synaptica.utils.logging import get_logger

logger = get_logger("analysis.pmid_extractor")

PMID_PATTERN = re.compile(r"\b\d{7,8}\b")


def extract_all_pmids(synaptica_path: str | Path) -> set[str]:
    """Scan all annotations.json files and extract every PubMed ID.

    Searches all string values in the JSON for patterns matching PMIDs.

    Returns:
        Set of unique PubMed ID strings.
    """
    path = Path(synaptica_path)
    files = list(path.rglob("annotations.json"))
    all_pmids: set[str] = set()

    for f in files:
        try:
            data = read_json(f)
            pmids = _extract_pmids_from_dict(data)
            all_pmids.update(pmids)
        except Exception:
            logger.warning("Failed to read: %s", f)

    logger.info("Extracted %d unique PMIDs from %d files", len(all_pmids), len(files))
    return all_pmids


def _extract_pmids_from_dict(obj) -> set[str]:
    """Recursively extract PMID-like strings from a nested dict/list structure."""
    pmids = set()

    if isinstance(obj, dict):
        for key, value in obj.items():
            if "pmid" in key.lower():
                if isinstance(value, list):
                    pmids.update(str(v) for v in value if str(v).isdigit())
                elif isinstance(value, str) and value.isdigit():
                    pmids.add(value)
            pmids.update(_extract_pmids_from_dict(value))

    elif isinstance(obj, list):
        for item in obj:
            pmids.update(_extract_pmids_from_dict(item))

    return pmids
