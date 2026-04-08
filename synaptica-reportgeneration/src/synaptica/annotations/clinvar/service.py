"""ClinVar annotation service.

Provides variant-level ClinVar clinical significance data from
the local Synaptica.db database.
"""

import re
from pathlib import Path

from synaptica.annotations.clinvar.cache import (
    load_accessions_cache,
    load_clinvar_cache,
)
from synaptica.utils.file_io import read_gene_list
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.clinvar")

PROTEIN_CHANGE_PATTERN = re.compile(r"p\.([A-Z])(\d+)([A-Z])")

AA_3LETTER = {
    "A": "Ala",
    "R": "Arg",
    "N": "Asn",
    "D": "Asp",
    "C": "Cys",
    "E": "Glu",
    "Q": "Gln",
    "G": "Gly",
    "H": "His",
    "I": "Ile",
    "L": "Leu",
    "K": "Lys",
    "M": "Met",
    "F": "Phe",
    "P": "Pro",
    "S": "Ser",
    "T": "Thr",
    "W": "Trp",
    "Y": "Tyr",
    "V": "Val",
}


class ClinVarService:
    """Annotation module for ClinVar variant data."""

    name = "clinvar"

    def __init__(self, config: dict):
        self.config = config
        gene_list = self._load_gene_list(config)
        self._variants, self._protein_cache = load_clinvar_cache(config["clinvar_path"], gene_list)
        self._db_path = Path(config["clinvar_path"]) / "Synaptica.db"

    def _load_gene_list(self, config: dict) -> list[str]:
        """Load gene list for targeted ClinVar loading."""
        gene_list_path = config.get("gene_list_path")
        if gene_list_path:
            try:
                df = read_gene_list(gene_list_path)
                return df["gene"].dropna().unique().tolist()
            except Exception as e:
                logger.warning("Could not load gene list for ClinVar: %s", e)
        return []

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return ClinVar data for a specific variant."""
        gene_data = self._variants.get(gene)
        if gene_data is None and gene not in [None, ""]:
            from synaptica.annotations.clinvar.cache import load_clinvar_cache_for_gene

            load_clinvar_cache_for_gene(self._db_path, gene, self._variants, self._protein_cache)
            gene_data = self._variants.get(gene)

        position_variants = (gene_data or {}).get(position, [])

        exact_matches = [v for v in position_variants if v.get("ref_aa") == ref_aa and v.get("alt_aa") == alt_aa]

        if not exact_matches:
            protein_change = f"p.{ref_aa}{position}{alt_aa}"
            protein_change_3letter = f"p.{AA_3LETTER.get(ref_aa, ref_aa)}{position}{AA_3LETTER.get(alt_aa, alt_aa)}"
            protein_data = self._protein_cache.get(gene)
            if protein_data:
                protein_variants = protein_data.get(protein_change_3letter, [])
                exact_matches = [v for v in protein_variants if v.get("protein_change") == protein_change_3letter]

        for var in exact_matches:
            vid = var.get("variation_id", "")
            var["accessions"] = self._accessions.get(vid, [])

        return {"variants": exact_matches, "count": len(exact_matches)}

    @property
    def _accessions(self):
        if not hasattr(self, "_accessions_cache"):
            variation_ids = []
            for gene_data in self._variants._store.values():
                if isinstance(gene_data, dict):
                    for variants in gene_data.values():
                        if isinstance(variants, list):
                            for v in variants:
                                vid = v.get("variation_id") if isinstance(v, dict) else None
                                if vid:
                                    variation_ids.append(vid)
            self._accessions_cache = load_accessions_cache(self.config["clinvar_path"], variation_ids)
        return self._accessions_cache

    def get_all_variants_for_gene(self, gene: str) -> dict[int, list[dict]]:
        """Get all ClinVar variants for a gene, grouped by position."""
        return self._variants.get(gene, {})

    def get_variants_at_position(self, gene: str, position: int) -> list[dict]:
        """Get all ClinVar variants at a specific position."""
        gene_data = self._variants.get(gene, {})
        return gene_data.get(position, [])
