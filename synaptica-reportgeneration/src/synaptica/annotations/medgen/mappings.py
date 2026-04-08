"""MedGen nomenclature mapping loader.

Loads NCBI MedGen files to resolve MIM numbers and MedGen CUIs
to human-readable disease and phenotype names.
"""

from pathlib import Path

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.medgen.mappings")


def load_medgen_mappings(medgen_path: str) -> dict[str, MemoryCache]:
    """Load all MedGen mapping files into MemoryCaches.

    Args:
        medgen_path: Directory containing MedGen files.

    Returns:
        Dict with 'mim_to_name', 'cui_to_name', 'hpo_to_omim' caches.
    """
    base = Path(medgen_path)
    caches = {
        "mim_to_name": MemoryCache("medgen_mim"),
        "cui_to_name": MemoryCache("medgen_cui"),
        "hpo_to_omim": MemoryCache("medgen_hpo"),
    }

    # Load NAMES.RRF -> CUI to preferred name
    names_path = base / "NAMES.RRF"
    if names_path.exists():
        with open(names_path, encoding="utf-8", errors="replace") as f:
            for line in f:
                parts = line.strip().split("|")
                if len(parts) >= 2:
                    cui = parts[0].strip()
                    name = parts[1].strip()
                    if cui and name:
                        caches["cui_to_name"].put(cui, name)
        logger.info("Loaded %d MedGen CUI names", caches["cui_to_name"].size)

    # Load mim2gene_medgen -> MIM number to gene/CUI
    mim_path = base / "mim2gene_medgen"
    if mim_path.exists():
        with open(mim_path, encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.startswith("#"):
                    continue
                parts = line.strip().split("\t")
                if len(parts) >= 5:
                    mim = parts[0].strip()
                    cui = parts[4].strip() if parts[4].strip() != "-" else ""
                    # Resolve MIM to name via CUI
                    name = caches["cui_to_name"].get(cui, "")
                    if mim and name:
                        caches["mim_to_name"].put(mim, name)
        logger.info("Loaded %d MIM-to-name mappings", caches["mim_to_name"].size)

    # Load MedGen_HPO_OMIM_Mapping.txt -> HPO to OMIM
    hpo_path = base / "MedGen_HPO_OMIM_Mapping.txt"
    if hpo_path.exists():
        with open(hpo_path, encoding="utf-8", errors="replace") as f:
            f.readline()  # skip header
            for line in f:
                parts = line.strip().split("|")
                if len(parts) >= 3:
                    hpo_id = parts[0].strip()
                    omim_id = parts[2].strip()
                    if hpo_id and omim_id:
                        existing = caches["hpo_to_omim"].get(hpo_id, [])
                        existing.append(omim_id)
                        caches["hpo_to_omim"].put(hpo_id, existing)
        logger.info("Loaded %d HPO-to-OMIM mappings", caches["hpo_to_omim"].size)

    return caches


def update_medgen(medgen_path: str) -> None:
    """Download latest MedGen mapping files from NCBI FTP."""
    import ftplib
    import gzip
    import shutil

    base = Path(medgen_path)
    base.mkdir(parents=True, exist_ok=True)

    ftp = ftplib.FTP("ftp.ncbi.nlm.nih.gov")
    ftp.login()

    files = {
        "MedGen_HPO_OMIM_Mapping.txt.gz": "/pub/medgen/MedGen_HPO_OMIM_Mapping.txt.gz",
        "NAMES.RRF.gz": "/pub/medgen/NAMES.RRF.gz",
    }

    for filename, remote_path in files.items():
        local = base / filename
        logger.info("Downloading %s", remote_path)
        with open(local, "wb") as f:
            ftp.retrbinary(f"RETR {remote_path}", f.write)

    ftp.quit()

    # Decompress gzipped files
    for gz_file in base.glob("*.gz"):
        output_name = gz_file.stem  # removes .gz extension
        output_path = base / output_name
        if not output_path.exists():
            with gzip.open(gz_file, "rb") as f_in, open(output_path, "wb") as f_out:
                shutil.copyfileobj(f_in, f_out)

    logger.info("MedGen update complete")
