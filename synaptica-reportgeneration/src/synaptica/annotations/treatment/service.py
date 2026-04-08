"""Treatment history annotation service.

Returns published treatment information for patients carrying
the queried variant from the Synaptica treatment dataset.
"""

from synaptica.annotations.treatment.loader import load_treatment_data
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.treatment")


class TreatmentService:
    """Annotation module for treatment history lookups."""

    name = "treatment"

    def __init__(self, config: dict):
        self.config = config
        self._cache = load_treatment_data(config["treatment_dataset"])

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return treatment history for the exact variant match."""
        key = (gene, position, ref_aa, alt_aa)
        entries = self._cache.get(key, [])

        effective = [e for e in entries if e.get("effectiveness") == "effective"]
        return {
            "treatment_history": entries,
            "effective_treatments": effective,
            "count": len(entries),
        }
