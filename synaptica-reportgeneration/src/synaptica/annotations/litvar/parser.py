"""LitVar2 JSONL record parser.

Reads individual variant records from the JSONL file at specific
byte offsets to find PubMed IDs for a given variant.
"""

import json
from pathlib import Path

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.litvar.parser")


def read_record_at_offset(jsonl_path: Path, offset: int) -> dict | None:
    """Read a single JSON record at a specific byte offset.

    Args:
        jsonl_path: Path to litvar2_variant.jsonl.
        offset: Byte offset to seek to.

    Returns:
        Parsed JSON object, or None on error.
    """
    try:
        with open(jsonl_path, "rb") as f:
            f.seek(offset)
            line = f.readline()
            return json.loads(line)
    except (json.JSONDecodeError, OSError):
        return None


def find_variant_pmids(
    jsonl_path: Path,
    offsets: list[int],
    gene: str,
    ref_aa: str,
    position: int,
    alt_aa: str,
) -> list[str]:
    """Search LitVar2 records at known gene offsets for a specific variant.

    Args:
        jsonl_path: Path to litvar2_variant.jsonl.
        offsets: List of byte offsets for this gene.
        gene: Gene symbol.
        ref_aa: Reference amino acid.
        position: Protein position.
        alt_aa: Alternate amino acid.

    Returns:
        List of PubMed IDs referencing this variant.
    """
    pmids = []

    for offset in offsets:
        record = read_record_at_offset(jsonl_path, offset)
        if record is None:
            continue

        # Check if this record matches the variant
        variant_name = record.get("name", "")
        record_gene = record.get("gene", "")

        if record_gene != gene:
            continue

        # Match by protein change notation (e.g., "R582C" or "p.Arg582Cys")
        short_notation = f"{ref_aa}{position}{alt_aa}"
        if short_notation in variant_name:
            record_pmids = record.get("pmids", [])
            pmids.extend(str(p) for p in record_pmids)

    return list(set(pmids))
