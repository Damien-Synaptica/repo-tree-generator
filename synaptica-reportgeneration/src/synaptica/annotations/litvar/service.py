"""LitVar2 literature mining annotation service.

Finds PubMed publications that specifically mention a given genetic
variant using NCBI's LitVar2 database.
"""

from pathlib import Path

from synaptica.annotations.litvar.index import load_gene_index
from synaptica.annotations.litvar.parser import find_variant_pmids
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.litvar")


class LitVarService:
    """Annotation module for LitVar2 variant-literature lookups."""

    name = "litvar"

    def __init__(self, config: dict):
        self.config = config
        self._litvar_path = config["litvar_db"]
        self._index = load_gene_index(self._litvar_path)
        self._jsonl_path = Path(self._litvar_path) / "litvar2_variants.json"

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return PubMed IDs from LitVar2 for this variant."""
        offsets = self._index.get(gene, [])

        if not offsets or not self._jsonl_path.exists():
            return {"litvar_pmids": [], "count": 0}

        pmids = find_variant_pmids(self._jsonl_path, offsets, gene, ref_aa, position, alt_aa)

        return {
            "litvar_pmids": pmids,
            "count": len(pmids),
        }
