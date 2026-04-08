"""Subcellular localization annotation service.

Provides subcellular compartment information for gene products.
"""

from pathlib import Path

from synaptica.annotations.subcellular.mapper import load_subcell_mappings
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.subcellular")


class SubcellularService:
    """Annotation module for subcellular localization."""

    name = "subcellular"

    def __init__(self, config: dict):
        self.config = config
        self._location_map = load_subcell_mappings(config["subcell_description_path"])
        self._base_svg = Path(config["default_subcellular_svg"])
        self._synaptica_path = config["synaptica_path"]
        self._gene_locations: dict[str, list[str]] = {}

    def set_gene_locations(self, gene: str, locations: list[str]) -> None:
        """Set subcellular locations for a gene (called by UniProt service)."""
        self._gene_locations[gene] = locations

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return subcellular location terms."""
        locations = self._gene_locations.get(gene, [])

        return {
            "locations": locations,
        }
