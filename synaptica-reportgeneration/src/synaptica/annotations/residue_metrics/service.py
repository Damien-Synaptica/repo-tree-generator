"""Residue distance metrics annotation service.

Wraps the pard-based distance calculations as an AnnotationModule.
"""

from synaptica.annotations.residue_metrics.distance import compute_distances
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.residue_metrics")


class ResidueMetricsService:
    """Annotation module for amino acid substitution distance metrics."""

    name = "residue_impact"

    def __init__(self, config: dict):
        self.config = config

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return BLOSUM62, Grantham, Miyata, and Sneath scores."""
        logger.debug(f"ResidueMetricsService::annotate({gene}, {ref_aa}, {position}, {alt_aa})")
        return compute_distances(ref_aa, alt_aa)
