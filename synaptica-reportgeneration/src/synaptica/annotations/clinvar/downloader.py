"""ClinVar XML downloader.

Downloads ClinVar data from NCBI FTP or uses tab-delimited format
which is faster to download and parse.
"""

import ftplib
from pathlib import Path

from synaptica.utils.logging import get_logger, log_download_start, log_download_progress, log_download_complete

logger = get_logger("annotations.clinvar.downloader")

# FTP paths
FTP_BASE = "ftp.ncbi.nlm.nih.gov"
TAB_DELIMITED_PATH = "/pub/clinvar/tab_delimited"


def download_clinvar_tab(clinvar_path: str) -> Path:
    """Download the tab-delimited ClinVar data (faster than XML).

    Downloads the key tab-delimited files needed for variant annotation:
    - variant_summary.txt.gz
    - clinvar_summary.txt.gz

    Args:
        clinvar_path: Directory to save downloads.

    Returns:
        Path to the variant_summary.txt.gz file.
    """
    base = Path(clinvar_path)
    base.mkdir(parents=True, exist_ok=True)

    # Tab-delimited files to download
    files_to_download = [
        ("variant_summary.txt.gz", "ClinVar variants"),
        ("clinvar_summary.txt.gz", "ClinVar submissions"),
    ]

    downloaded_files = []

    logger.info("Connecting to NCBI FTP for ClinVar tab-delimited data")
    ftp = ftplib.FTP(FTP_BASE)
    ftp.login()
    ftp.cwd(TAB_DELIMITED_PATH)

    for filename, desc in files_to_download:
        dest = base / filename

        # Check if already exists and is recent (within 7 days)
        if dest.exists():
            import time

            age_days = (time.time() - dest.stat().st_mtime) / 86400
            if age_days < 7:
                logger.info(f"Using cached: {filename}")
                downloaded_files.append(dest)
                continue

        log_download_start(logger, f"ClinVar {filename}", "~200MB")

        try:
            with open(dest, "wb") as f:

                def callback(data):
                    f.write(data)

                ftp.retrbinary(f"RETR {filename}", callback)

            log_download_complete(logger, f"ClinVar {filename}", 1, 0)
            downloaded_files.append(dest)
        except Exception as e:
            logger.warning(f"Failed to download {filename}: {e}")
            if dest.exists():
                dest.unlink()

    ftp.quit()

    if downloaded_files:
        logger.info(f"ClinVar download complete: {len(downloaded_files)} files")
        return downloaded_files[0]

    raise FileNotFoundError("Failed to download any ClinVar files")


def download_clinvar_xml(clinvar_path: str) -> Path:
    """Download the ClinVar XML release from NCBI FTP.

    Downloads ClinVarVCVRelease_*.xml.gz (~4GB) - the full XML release.
    Consider using download_clinvar_tab() for faster download.

    Args:
        clinvar_path: Directory to save the download.

    Returns:
        Path to the downloaded file.
    """
    base = Path(clinvar_path)
    base.mkdir(parents=True, exist_ok=True)
    dest = base / "ClinVarVCVRelease.xml.gz"

    log_download_start(logger, "ClinVar XML", "~4GB")

    logger.info("Connecting to NCBI FTP for ClinVar XML download")
    ftp = ftplib.FTP(FTP_BASE)
    ftp.login()
    ftp.cwd("/pub/clinvar/xml")

    # Find the latest release file
    files = ftp.nlst()
    xml_files = [f for f in files if f.startswith("ClinVarVCVRelease") and f.endswith(".xml.gz")]

    if not xml_files:
        ftp.quit()
        raise FileNotFoundError("No ClinVar XML release files found on FTP")

    latest = sorted(xml_files)[-1]
    logger.info("Downloading ClinVar: %s", latest)

    with open(dest, "wb") as f:

        def callback(data):
            f.write(data)

        ftp.retrbinary(f"RETR {latest}", callback)

    ftp.quit()
    log_download_complete(logger, "ClinVar XML", 1, 0)
    return dest
