"""Human Phenotype Ontology annotation service.

Provides HPO term resolution for phenotype descriptions referenced
by other annotation modules.
"""

from synaptica.annotations.hpo.parser import parse_hpo_obo
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.hpo")


class HPOService:
    """Annotation module for HPO term lookups."""

    name = "hpo"

    def __init__(self, config: dict):
        self.config = config
        self._cache = parse_hpo_obo(config["hpo_path"])

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return HPO availability info (terms are resolved on demand by other modules)."""
        return {
            "available_terms": self._cache.size,
        }

    def get_term_name(self, hpo_id: str) -> str:
        """Resolve an HPO term ID (HP:XXXXXXX) to its name."""
        return self._cache.get(hpo_id, "")
