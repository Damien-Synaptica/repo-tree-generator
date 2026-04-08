"""ClinicalTrials.gov data downloader.

Uses the ClinicalTrials.gov API for reliable downloads with progress tracking.
"""

import json
import time
from pathlib import Path

import requests

from synaptica.utils.logging import get_logger, log_download_start, log_download_progress, log_download_complete

logger = get_logger("annotations.clinical_trials.downloader")

# ClinicalTrials.gov API v2 base URL for bulk downloads
CTG_API_BASE = "https://clinicaltrials.gov/api/v2/studies"
# Maximum page size allowed by the API
CTG_PAGE_SIZE = 1000


def download_clinical_trials(output_dir: str) -> Path | None:
    """Download the ClinicalTrials.gov dataset.

    Uses the ClinicalTrials.gov API for reliable downloads.

    Args:
        output_dir: Directory to save ctg-studies.json.

    Returns:
        Path to the downloaded file, or None on failure.
    """
    base = Path(output_dir)
    base.mkdir(parents=True, exist_ok=True)
    dest = base / "ctg-studies.json"

    log_download_start(logger, "ClinicalTrials.gov", "~50MB")
    start_time = time.time()
    result = _download_via_api(dest)

    if result:
        log_download_complete(logger, "ClinicalTrials.gov", _count_studies(dest), time.time() - start_time)

    return result


def _count_studies(dest: Path) -> int:
    """Count number of studies in the JSONL file."""
    try:
        with open(dest) as f:
            return sum(1 for _ in f)
    except Exception:
        return 0


def _download_via_api(dest: Path) -> Path | None:
    """Download studies via the ClinicalTrials.gov REST API v2.

    Paginates through all results and writes one JSON object per line.
    """
    try:
        total_fetched = 0
        next_token = None

        with open(dest, "w") as f:
            while True:
                params = {
                    "format": "json",
                    "pageSize": CTG_PAGE_SIZE,
                }
                if next_token:
                    params["pageToken"] = next_token

                resp = requests.get(CTG_API_BASE, params=params, timeout=60)
                resp.raise_for_status()
                data = resp.json()

                studies = data.get("studies", [])
                for study in studies:
                    f.write(json.dumps(study, ensure_ascii=False) + "\n")
                    total_fetched += 1

                # Log progress every 5000
                if total_fetched % 5000 == 0:
                    log_download_progress(logger, total_fetched, 0, "studies")

                next_token = data.get("nextPageToken")
                if not next_token or not studies:
                    break

                # Rate limit
                time.sleep(0.3)

        logger.info(f"Downloaded {total_fetched:,} studies to {dest}")
        return dest

    except Exception:
        logger.exception("API download failed")
        if dest.exists():
            dest.unlink()
        return None
