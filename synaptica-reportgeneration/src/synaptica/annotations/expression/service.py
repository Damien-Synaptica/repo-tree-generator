"""Expression annotation service.

Provides tissue and brain expression data from Human Protein Atlas.
"""

from synaptica.annotations.expression.brain import get_brain_expression
from synaptica.annotations.expression.loader import load_brain_expression, load_tissue_expression, load_tissue_expression_new
from synaptica.annotations.expression.tissue import get_tissue_expression, get_tissue_expression_new
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.expression")


class ExpressionService:
    """Annotation module for HPA tissue and brain expression."""

    name = "expression"

    def __init__(self, config: dict):
        self.config = config
        #self._tissue_cache = load_tissue_expression(config["hpa_path"])
        self._brain_cache = load_brain_expression(config["hpa_path"])

        self._tissue_db = load_tissue_expression_new(config['hpa_path'])

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return tissue and brain expression data."""
        #tissue_data = get_tissue_expression(self._tissue_cache, gene)
        tissue_data = get_tissue_expression_new(gene, self._tissue_db)
        brain_data = get_brain_expression(self._brain_cache, gene)

        return {
            "tissue_expression": tissue_data,
            "brain_expression": brain_data,
        }
