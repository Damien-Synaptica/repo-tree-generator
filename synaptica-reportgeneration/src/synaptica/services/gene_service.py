"""Gene list management and Ensembl API queries."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
import requests

from synaptica.domain.gene import Gene
from synaptica.utils.file_io import read_gene_list
from synaptica.utils.logging import get_logger

logger = get_logger("service.gene")

ENSEMBL_REST = "https://rest.ensembl.org"


def load_genes(config: dict) -> list[Gene]:
    """Load all genes from the gene list CSV into Gene domain objects."""
    df = read_gene_list(Path(config["gene_list_path"]))
    return [Gene.from_gene_list_row(row) for _, row in df.iterrows()]


def fetch_ensembl_sequence(transcript_id: str) -> dict:
    """Fetch coding and protein sequences from Ensembl REST API."""
    cds_url = f"{ENSEMBL_REST}/sequence/id/{transcript_id}?type=cds"
    protein_url = f"{ENSEMBL_REST}/sequence/id/{transcript_id}?type=protein"

    headers = {"Content-Type": "application/json"}

    cds_resp = requests.get(cds_url, headers=headers, timeout=10)
    cds_resp.raise_for_status()

    protein_resp = requests.get(protein_url, headers=headers, timeout=10)
    protein_resp.raise_for_status()

    return {
        "cds": cds_resp.json().get("seq", ""),
        "protein": protein_resp.json().get("seq", ""),
    }


def rebuild_gene_list(config: dict) -> None:
    """Regenerate the gene list by querying Ensembl for latest identifiers."""
    gene_list_path = Path(config["gene_list_path"])
    df = read_gene_list(gene_list_path)

    logger.info("Rebuilding gene list: %d genes", len(df))

    enst_col = "MANE_ENST" if "MANE_ENST" in df.columns else "ENST"

    genes_to_verify = []
    for idx, row in df.iterrows():
        gene = row["gene"]
        raw_enst = str(row.get(enst_col, ""))
        transcript = raw_enst.split(".")[0] if raw_enst else ""
        if transcript:
            genes_to_verify.append((gene, transcript, raw_enst))

    def verify_gene(args):
        gene, transcript, raw_enst = args
        try:
            seqs = fetch_ensembl_sequence(transcript)
            return (
                gene,
                transcript,
                len(seqs["cds"]),
                len(seqs["protein"]),
                None,
            )
        except requests.RequestException as e:
            return (gene, raw_enst, 0, 0, str(e))

    with ThreadPoolExecutor(max_workers=30) as executor:
        futures = {executor.submit(verify_gene, args): args for args in genes_to_verify}
        for future in as_completed(futures):
            gene, transcript, cds_len, protein_len, error = future.result()
            if error:
                logger.warning("Failed to verify %s (%s)", gene, transcript)
            else:
                logger.debug(
                    "Verified %s (%s): CDS=%d bp, protein=%d aa",
                    gene,
                    transcript,
                    cds_len,
                    protein_len,
                )

    df.to_csv(gene_list_path, index=False)
    logger.info("Gene list saved: %s", gene_list_path)
