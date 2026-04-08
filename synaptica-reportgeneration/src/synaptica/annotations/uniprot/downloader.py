"""UniProt XML downloader.

Downloads UniProt XML files for each gene in the gene list.
"""

import time
from pathlib import Path

import requests

from synaptica.utils.file_io import read_gene_list
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.uniprot.downloader")

UNIPROT_URL = "https://rest.uniprot.org/uniprotkb/{accession}.xml"


def download_uniprot_xml(uniprot_path: str, gene_list_path: str) -> Path:
    """Download UniProt XML files for all genes in the gene list.

    Args:
        uniprot_path: Directory to save the XML files.
        gene_list_path: Path to the gene list CSV.

    Returns:
        Path to the UniProt directory.
    """
    base = Path(uniprot_path)
    base.mkdir(parents=True, exist_ok=True)

    gene_list = read_gene_list(gene_list_path)

    genes = gene_list["gene"].tolist()
    uniprot_ids = gene_list["UniProtID"].tolist()

    logger.info("Downloading UniProt XML for %d genes", len(genes))

    success_count = 0
    fail_count = 0
    skipped_count = 0

    for gene, uniprot_id in zip(genes, uniprot_ids):
        if not uniprot_id or uniprot_id == "None":
            logger.warning("No UniProt ID for gene %s, skipping", gene)
            skipped_count += 1
            continue

        dest = base / f"{gene}.xml"
        if dest.exists():
            logger.debug("Skipping %s (already exists)", gene)
            skipped_count += 1
            continue

        url = UNIPROT_URL.format(accession=uniprot_id)
        try:
            resp = requests.get(url, timeout=60)
            if resp.status_code == 200:
                dest.write_bytes(resp.content)
                success_count += 1
                if success_count % 10 == 0:
                    logger.info("Downloaded %d/%d UniProt XML files", success_count, len(genes))
            else:
                logger.warning("Failed to download %s: HTTP %d", gene, resp.status_code)
                fail_count += 1
        except requests.RequestException:
            logger.exception("Error downloading %s", gene)
            fail_count += 1

        time.sleep(0.1)

    logger.info(
        "UniProt download complete: %d downloaded, %d skipped, %d failed",
        success_count,
        skipped_count,
        fail_count,
    )

    return base
