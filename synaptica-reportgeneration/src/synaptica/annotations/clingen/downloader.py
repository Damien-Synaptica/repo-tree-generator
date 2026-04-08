"""ClinGen data downloader.

Downloads gene-disease validity CSV and actionability JSON files
from ClinGen servers.
"""

from pathlib import Path

import requests

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.clingen.downloader")

VALIDITY_URL = "https://search.clinicalgenome.org/kb/gene-validity/download"
ADULT_ACTION_URL = "https://actionability.clinicalgenome.org/ac/Adult/api/summ"
PEDIATRIC_ACTION_URL = "https://actionability.clinicalgenome.org/ac/Pediatric/api/summ"


def download_clingen_files(clingen_path: str) -> None:
    """Download all ClinGen data files.

    Args:
        clingen_path: Directory to save files.
    """
    base = Path(clingen_path)
    base.mkdir(parents=True, exist_ok=True)

    files = {
        "gene-disease-validity.csv": VALIDITY_URL,
        "adult-actionability.json": ADULT_ACTION_URL,
        "pediatric-actionability.json": PEDIATRIC_ACTION_URL,
    }

    for filename, url in files.items():
        dest = base / filename
        logger.info("Downloading ClinGen %s", filename)
        try:
            resp = requests.get(url, timeout=120)
            resp.raise_for_status()
            dest.write_bytes(resp.content)
            logger.info("Saved: %s", dest)
        except requests.RequestException:
            logger.exception("Failed to download %s", url)

    logger.info("ClinGen update complete")
