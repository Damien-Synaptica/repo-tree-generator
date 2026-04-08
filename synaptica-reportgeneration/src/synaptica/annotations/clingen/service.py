"""ClinGen gene-disease validity annotation service.

Retrieves expert-curated gene-disease validity classifications
and clinical actionability assessments from ClinGen.
"""

from synaptica.annotations.clingen.parser import parse_actionability_json, parse_validity_csv
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.clingen")


class ClinGenService:
    """Annotation module for ClinGen gene-disease validity."""

    name = "clingen"

    def __init__(self, config: dict):
        self.config = config
        clingen_path = config["clingen_path"]
        self._validity = parse_validity_csv(clingen_path)
        self._adult_action = parse_actionability_json(clingen_path, "adult")
        self._pediatric_action = parse_actionability_json(clingen_path, "pediatric")

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return ClinGen validity and actionability data for the gene."""
        validity = self._validity.get(gene, [])
        adult = self._adult_action.get(gene, [])
        pediatric = self._pediatric_action.get(gene, [])

        return {
            "validity": validity,
            "actionability": {
                "adult": adult,
                "pediatric": pediatric,
            },
        }
