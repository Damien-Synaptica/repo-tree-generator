"""VEP annotation service.

Provides variant consequence annotations including pathogenicity
predictions from the pre-computed VEP output.
"""

from synaptica.annotations.vep.cache import load_vep_cache
from synaptica.annotations.vep.matcher import match_variant
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.vep")


class VEPService:
    """Annotation module for Ensembl VEP data."""

    name = "vep"

    def __init__(self, config: dict):
        self.config = config
        cache = load_vep_cache(config["VEP_path"])
        self._vep_data = {k: v for k, v in cache.items()}

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return VEP annotations for a specific variant."""
        match = match_variant(self._vep_data, gene, ref_aa, position, alt_aa)

        if match is None:
            logger.debug("No VEP data for %s_%s_%d_%s", gene, ref_aa, position, alt_aa)
            return {}

        return {
            "consequence": match.get("consequence", ""),
            "hgvsc": match.get("hgvsc", ""),
            "hgvsp": match.get("hgvsp", ""),
            "exon": match.get("exon", ""),
            "rsid": match.get("rsid", ""),
            "gnomad_af": match.get("gnomad_af"),
            "chromosome": match.get("chromosome", ""),
            "mane_select": match.get("mane_select", ""),
            "phenotypes": match.get("phenotypes", ""),
            "pathogenicity": {
                "alphamissense": {
                    "score": match.get("alphamissense_score"),
                    "label": match.get("alphamissense_label", ""),
                },
                "cadd_phred": match.get("cadd_phred"),
                "revel": match.get("revel_score"),
                "sift": {
                    "score": match.get("sift_score"),
                    "label": match.get("sift_label", ""),
                },
                "polyphen": {
                    "score": match.get("polyphen_score"),
                    "label": match.get("polyphen_label", ""),
                },
                "mutation_assessor": match.get("mutation_assessor_score"),
            },
        }
