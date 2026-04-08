"""Jensen Lab DISEASES database parser.

Loads per-gene disease association TSV files (text-mining and
knowledge-based) and filters by Disease Ontology depth.
"""

from pathlib import Path

import pandas as pd

from synaptica.annotations.diseases.ontology import DiseaseOntology
from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.diseases.parser")


def load_diseases_data(
    diseases_path: str,
    ontology: DiseaseOntology,
    gene_list: list[str],
    min_depth: int = 2,
) -> tuple[MemoryCache, MemoryCache]:
    """Load per-gene disease TSVs into text-mining and knowledge caches.

    Args:
        diseases_path: Directory containing per-gene TSV files.
        ontology: Parsed DiseaseOntology for depth filtering.
        gene_list: List of gene symbols to load.
        min_depth: Minimum DO hierarchy depth to include (filters broad terms).

    Returns:
        Tuple of (textmining_cache, knowledge_cache) keyed by gene.
    """
    base = Path(diseases_path)
    textmining = MemoryCache("diseases_textmining")
    knowledge = MemoryCache("diseases_knowledge")

    for gene in gene_list:
        # Text-mining associations
        tm_path = base / f"{gene}_textmining.tsv"
        if tm_path.exists():
            tm_entries = _parse_disease_tsv(tm_path, ontology, min_depth)
            textmining.put(gene, tm_entries)

        # Knowledge-based associations
        kn_path = base / f"{gene}_knowledge.tsv"
        if kn_path.exists():
            kn_entries = _parse_disease_tsv(kn_path, ontology, min_depth)
            knowledge.put(gene, kn_entries)

    logger.info(
        "Loaded disease associations: textmining=%d genes, knowledge=%d genes",
        textmining.size,
        knowledge.size,
    )
    return textmining, knowledge


def _parse_disease_tsv(
    path: Path,
    ontology: DiseaseOntology,
    min_depth: int,
) -> list[dict]:
    """Parse a single disease TSV file with depth filtering.

    Args:
        path: Path to the TSV file.
        ontology: Disease Ontology for depth filtering.
        min_depth: Minimum depth to include.

    Returns:
        List of filtered disease association dicts.
    """
    entries = []

    try:
        df = pd.read_csv(
            path, sep="\t", header=None, names=["gene_id", "gene_name", "disease_id", "disease_name", "score"]
        )
    except Exception:
        logger.warning("Failed to parse disease TSV: %s", path)
        return entries

    for _, row in df.iterrows():
        disease_id = str(row.get("disease_id", ""))
        # Extract DOID if present
        doid = disease_id if disease_id.startswith("DOID:") else ""

        # Apply depth filter
        if doid and ontology.size > 0:
            depth = ontology.get_depth(doid)
            if depth < min_depth:
                continue

        entries.append(
            {
                "disease_id": disease_id,
                "disease_name": row.get("disease_name", ""),
                "score": row.get("score", 0),
            }
        )

    return entries


BULK_URLS = {
    "textmining": "https://download.jensenlab.org/human_disease_textmining_full.tsv",
    "knowledge": "https://download.jensenlab.org/human_disease_knowledge_full.tsv",
}


def update_diseases_db(diseases_path: str, gene_list: list[str]) -> None:
    """Download bulk disease association files from Jensen Lab and split by gene."""
    import requests

    from synaptica.utils.logging import log_download_start, log_download_progress, log_download_complete

    base = Path(diseases_path)
    base.mkdir(parents=True, exist_ok=True)

    gene_set = set(gene_list)

    for dtype, url in BULK_URLS.items():
        log_download_start(logger, f"DISEASES {dtype}", "~50MB")

        try:
            resp = requests.get(url, timeout=300, stream=True)
            resp.raise_for_status()
            total_size = int(resp.headers.get("content-length", 0))
        except requests.RequestException:
            logger.exception("Failed to download DISEASES %s bulk file", dtype)
            continue

        # Download and process
        gene_rows: dict[str, list[str]] = {}
        downloaded = 0

        for line in resp.iter_lines():
            downloaded += len(line) + 1
            parts = line.decode("utf-8").split("\t")
            if len(parts) < 2:
                continue
            gene_name = parts[1]
            if gene_name in gene_set:
                gene_rows.setdefault(gene_name, []).append(line.decode("utf-8"))

            if downloaded % 1000000 == 0 and total_size > 0:
                log_download_progress(logger, downloaded, total_size, "bytes")

        # Write per-gene files
        written = 0
        for gene_name, rows in gene_rows.items():
            dest = base / f"{gene_name}_{dtype}.tsv"
            dest.write_text("\n".join(rows) + "\n", encoding="utf-8")
            written += 1

        log_download_complete(logger, f"DISEASES {dtype}", written, 0)

    logger.info(f"DISEASES DB update complete for {len(gene_list)} genes")
