"""Clinical trials annotation service.

Searches ClinicalTrials.gov data for trials related to each gene
in the Synaptica panel.
"""

from synaptica.annotations.clinical_trials.search import load_gene_trials
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.clinical_trials")


class ClinicalTrialsService:
    """Annotation module for ClinicalTrials.gov data."""

    name = "clinical_trials"

    def __init__(self, config: dict):
        self.config = config
        self._cache = load_gene_trials(config["clinical_trial_db"])

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return clinical trials related to the gene."""
        trials = self._cache.get(gene, [])
        return {
            "trials": trials,
            "count": len(trials),
        }
