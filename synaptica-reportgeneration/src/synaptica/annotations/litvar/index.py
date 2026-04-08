"""LitVar2 byte-offset index builder.

Builds and loads a gene -> byte-offset index for the large
litvar2_variant.jsonl file, enabling fast O(1) lookups.
"""

import json
import subprocess
from pathlib import Path

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.litvar.index")


def build_gene_index(litvar_path: str) -> dict[str, list[int]]:
    """Build a gene-to-byte-offset index from the LitVar2 JSONL file.

    Uses grep -b for fast byte-offset extraction, then stores
    as litvar2_gene_index.json.

    Args:
        litvar_path: Directory containing litvar2_variant.jsonl.

    Returns:
        Dict mapping gene names to lists of byte offsets.
    """
    base = Path(litvar_path)
    jsonl_file = base / "litvar2_variants.json"
    index_file = base / "litvar2_gene_index.json"

    if not jsonl_file.exists():
        logger.warning("LitVar2 JSON not found: %s", jsonl_file)
        return {}

    logger.info("Building LitVar2 gene index from %s", jsonl_file)
    index: dict[str, list[int]] = {}

    # Use grep -b to get byte offsets efficiently
    try:
        result = subprocess.run(
            ["grep", "-b", "-n", ".", str(jsonl_file)],
            capture_output=True,
            text=True,
            timeout=600,
        )
        for line in result.stdout.splitlines():
            # Format: byte_offset:line_number:content
            parts = line.split(":", 2)
            if len(parts) < 3:
                continue
            byte_offset = int(parts[0])
            content = parts[2]
            try:
                obj = json.loads(content)
                gene = obj.get("gene", "")
                if gene:
                    if isinstance(gene, list):
                        for g in gene:
                            if g not in index:
                                index[g] = []
                            index[g].append(byte_offset)
                    elif isinstance(gene, str):
                        if gene not in index:
                            index[gene] = []
                        index[gene].append(byte_offset)
            except (json.JSONDecodeError, ValueError):
                continue
    except (subprocess.TimeoutExpired, FileNotFoundError):
        # Fallback: line-by-line reading
        logger.info("grep unavailable, falling back to line-by-line index build")
        with open(jsonl_file, "rb") as f:
            while True:
                offset = f.tell()
                line = f.readline()
                if not line:
                    break
                try:
                    obj = json.loads(line)
                    gene = obj.get("gene", "")
                    if gene:
                        if isinstance(gene, list):
                            for g in gene:
                                if g not in index:
                                    index[g] = []
                                index[g].append(offset)
                        elif isinstance(gene, str):
                            if gene not in index:
                                index[gene] = []
                            index[gene].append(offset)
                except (json.JSONDecodeError, ValueError):
                    continue

    # Save index
    with open(index_file, "w") as f:
        json.dump(index, f)

    logger.info("Built LitVar2 index: %d genes", len(index))
    return index


def load_gene_index(litvar_path: str) -> dict[str, list[int]]:
    """Load the pre-built gene index, building it if needed.

    Args:
        litvar_path: Directory containing LitVar2 files.

    Returns:
        Dict mapping gene names to byte offset lists.
    """
    base = Path(litvar_path)
    index_file = base / "litvar2_gene_index.json"

    if index_file.exists():
        with open(index_file) as f:
            index = json.load(f)
        logger.info("Loaded LitVar2 index: %d genes", len(index))
        return index

    return build_gene_index(litvar_path)
