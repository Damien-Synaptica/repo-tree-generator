"""IUPHAR drug interactions annotation service.

Returns approved drugs and pharmacological ligands that interact
with the protein encoded by a given gene.
"""

from synaptica.annotations.drugs.loader import load_iuphar_data
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.drugs")


class DrugsService:
    """Annotation module for IUPHAR drug-target interactions."""

    name = "drugs"

    def __init__(self, config: dict):
        self.config = config
        self._cache = load_iuphar_data(config["iuphar_path"])

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return IUPHAR drug interactions for the gene."""
        interactions = self._cache.get(gene, [])
        return {
            "iuphar_interactions": interactions,
            "count": len(interactions),
        }
