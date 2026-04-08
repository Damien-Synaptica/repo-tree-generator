"""MedGen nomenclature annotation service.

Resolves MIM numbers and MedGen CUIs to human-readable disease
and phenotype names. Used by other modules to resolve raw identifiers.
"""

from synaptica.annotations.medgen.mappings import load_medgen_mappings
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.medgen")


class MedGenService:
    """Annotation module for MedGen name resolution."""

    name = "medgen"

    def __init__(self, config: dict):
        self.config = config
        caches = load_medgen_mappings(config["medgen_path"])
        self._mim_cache = caches["mim_to_name"]
        self._cui_cache = caches["cui_to_name"]
        self._hpo_cache = caches["hpo_to_omim"]

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return MedGen resolution info (placeholder for pipeline assembly)."""
        return {
            "available_mim_entries": self._mim_cache.size,
            "available_cui_entries": self._cui_cache.size,
        }

    def get_mim_name(self, mim_number: str) -> str:
        """Resolve a MIM number to its disease name."""
        return self._mim_cache.get(str(mim_number), "")

    def get_medgen_name(self, medgen_id: str) -> str:
        """Resolve a MedGen CUI to its concept name."""
        return self._cui_cache.get(str(medgen_id), "")

    def get_hpo_omim(self, hpo_id: str) -> list[str]:
        """Resolve an HPO term to associated OMIM IDs."""
        return self._hpo_cache.get(str(hpo_id), [])
