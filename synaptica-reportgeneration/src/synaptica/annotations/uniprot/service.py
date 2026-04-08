"""UniProt protein annotations service.

Provides gene info, protein features at position, disease
associations, and sequence data from parsed UniProt XMLs.
"""

from synaptica.annotations.uniprot.cache import UniProtCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.uniprot")


class UniProtService:
    """Annotation module for UniProt protein data."""

    name = "uniprot"

    def __init__(self, config: dict):
        self.config = config
        self._cache = UniProtCache()
        self._cache.load(config["uniprot_path"], config["gene_list_path"])

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return UniProt gene info, features at position, and diseases."""
        gene_info = self._cache.gene_info.get(gene, {})
        features = self._cache.get_features_at_position(gene, position)
        disease = self._cache.disease.get(gene, [])

        return {
            "gene_info": gene_info,
            "features_at_position": features,
            "disease_associations": disease,
        }

    def get_gene_info(self, gene: str) -> dict:
        """Get gene identification and function info."""
        return self._cache.gene_info.get(gene, {})

    def get_features_at_position(self, gene: str, position: int) -> list[dict]:
        """Get protein features overlapping a residue position."""
        return self._cache.get_features_at_position(gene, position)

    def get_disease_info(self, gene: str) -> list[dict]:
        """Get OMIM and Orphanet disease associations."""
        return self._cache.disease.get(gene, [])

    def get_sequence(self, gene: str) -> dict:
        """Get canonical protein sequence and length."""
        return self._cache.sequences.get(gene, {"sequence": "", "length": 0})

    def get_subcellular_locations(self, gene: str) -> list[str]:
        """Get subcellular location terms for a gene."""
        return self._cache.subcellular.get(gene, [])

    def get_synonyms(self, gene: str) -> list[str]:
        """Get gene name synonyms."""
        return self._cache.synonyms.get(gene, [])
