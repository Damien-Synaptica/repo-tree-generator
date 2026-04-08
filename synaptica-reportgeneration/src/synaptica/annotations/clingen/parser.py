"""ClinGen data parser.

Parses gene-disease validity CSV and actionability JSON files
into gene-level lookup structures.
"""

import csv
import json
from pathlib import Path

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.clingen.parser")


def parse_validity_csv(clingen_path: str) -> MemoryCache:
    """Parse gene-disease-validity.csv into a gene-keyed cache.

    Args:
        clingen_path: Directory containing ClinGen files.

    Returns:
        MemoryCache mapping gene -> list of validity classifications.
    """
    cache = MemoryCache("clingen_validity")
    path = Path(clingen_path) / "gene-disease-validity.csv"

    if not path.exists():
        logger.warning("ClinGen validity CSV not found: %s", path)
        return cache

    with open(path, encoding="utf-8") as f:
        lines = []
        in_data = False
        for line in f:
            if line.startswith("#"):
                continue
            if "GENE SYMBOL" in line and "DISEASE LABEL" in line:
                in_data = True
                continue
            if not in_data:
                continue
            stripped = line.strip()
            if not stripped or stripped.startswith("+") or (stripped.startswith('"') and "+" in stripped):
                continue
            lines.append(line)

    fieldnames = [
        "GENE SYMBOL",
        "GENE ID (HGNC)",
        "DISEASE LABEL",
        "DISEASE ID (MONDO)",
        "MOI",
        "SOP",
        "CLASSIFICATION",
        "ONLINE REPORT",
        "CLASSIFICATION DATE",
        "GCEP",
    ]

    reader = csv.DictReader(lines, fieldnames=fieldnames)
    for row in reader:
        gene = row.get("GENE SYMBOL", "").strip()
        if not gene:
            continue

        entry = {
            "gene": gene,
            "disease": row.get("DISEASE LABEL", ""),
            "classification": row.get("CLASSIFICATION", ""),
            "moi": row.get("MOI", ""),
            "sop": row.get("SOP", ""),
            "gcep": row.get("GCEP", ""),
        }

        existing = cache.get(gene, [])
        existing.append(entry)
        cache.put(gene, existing)

    logger.info("Parsed ClinGen validity for %d genes", cache.size)
    return cache


def parse_actionability_json(clingen_path: str, context: str) -> MemoryCache:
    """Parse actionability JSON into a gene-keyed cache.

    Args:
        clingen_path: Directory containing ClinGen files.
        context: Either 'adult' or 'pediatric'.

    Returns:
        MemoryCache mapping gene -> actionability data.
    """
    cache = MemoryCache(f"clingen_{context}_actionability")
    path = Path(clingen_path) / f"{context}-actionability.json"

    if not path.exists():
        logger.warning("ClinGen %s actionability not found: %s", context, path)
        return cache

    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    entries = data if isinstance(data, list) else data.get("results", data.get("data", []))

    context_capitalized = context.capitalize()

    for entry in entries:
        context_data = entry.get("context", {}).get(context_capitalized, {})
        genes_list = context_data.get("genes", [])
        for gene_entry in genes_list:
            gene = gene_entry.get("gene", "")
            if gene:
                existing = cache.get(gene, [])
                existing.append(entry)
                cache.put(gene, existing)

    logger.info("Parsed ClinGen %s actionability for %d genes", context, cache.size)
    return cache
