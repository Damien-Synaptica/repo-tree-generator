"""PDB structure downloader.

Downloads protein structure files from the Protein Data Bank
using BioPython's PDBList module.
"""

from pathlib import Path

from synaptica.utils.logging import get_logger
from synaptica.utils.parallel import parallel_map

logger = get_logger("annotations.pdb.downloader")


def download_pdb_structure(pdb_id: str, pdb_directory: str) -> Path | None:
    """Download a single PDB structure file.

    Args:
        pdb_id: PDB identifier (e.g., '6MOO').
        pdb_directory: Directory to save PDB files.

    Returns:
        Path to the downloaded file, or None on failure.
    """
    try:
        from Bio.PDB import PDBList

        pdbl = PDBList(verbose=False)
        path = pdbl.retrieve_pdb_file(
            pdb_id,
            pdir=pdb_directory,
            file_format="pdb",
        )
        if path:
            return Path(path)
    except Exception:
        logger.warning("Failed to download PDB: %s", pdb_id)
    return None


def download_all_pdb_structures(
    pdb_ids: list[str],
    pdb_directory: str,
    max_workers: int = 4,
) -> list[Path]:
    """Download PDB structures for all provided IDs in parallel.

    Args:
        pdb_ids: List of PDB identifiers.
        pdb_directory: Directory to save files.
        max_workers: Number of parallel download threads.

    Returns:
        List of paths to downloaded files.
    """
    base = Path(pdb_directory)
    base.mkdir(parents=True, exist_ok=True)

    # Filter out already-downloaded structures
    to_download = []
    for pdb_id in pdb_ids:
        # Check common PDB file naming patterns
        existing = list(base.glob(f"*{pdb_id.lower()}*"))
        if not existing:
            to_download.append(pdb_id)

    if not to_download:
        logger.info("All %d PDB structures already downloaded", len(pdb_ids))
        return []

    logger.info("Downloading %d PDB structures (%d already exist)", len(to_download), len(pdb_ids) - len(to_download))

    results = parallel_map(
        lambda pid: download_pdb_structure(pid, pdb_directory),
        to_download,
        max_workers=max_workers,
        desc="PDB downloads",
    )

    downloaded = [r for r in results if r is not None]
    logger.info("Downloaded %d/%d PDB structures", len(downloaded), len(to_download))
    return downloaded
