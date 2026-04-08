"""Jensen Lab DISEASES database annotation service.

Provides gene-disease associations from text-mining and curated
knowledge bases, filtered by Disease Ontology depth.
"""

from synaptica.annotations.diseases.ontology import DiseaseOntology
from synaptica.annotations.diseases.parser import load_diseases_data
from synaptica.utils.file_io import read_gene_list
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.diseases")


class DiseasesService:
    """Annotation module for Jensen Lab DISEASES associations."""

    name = "diseases_db"

    def __init__(self, config: dict):
        self.config = config

        # Parse Disease Ontology hierarchy
        self._ontology = DiseaseOntology()
        self._ontology.parse_obo(config["disease_ontology_file"])

        # Load gene list to know which genes to load
        gene_list = read_gene_list(config["gene_list_path"])
        genes = gene_list["gene"].tolist()

        min_depth = config.get("disease_min_depth", 2)

        self._textmining, self._knowledge = load_diseases_data(
            config["diseases_db"], self._ontology, genes, min_depth
        )

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return text-mining and knowledge-based disease associations for the gene."""
        return {
            "textmining": self._textmining.get(gene, []),
            "knowledge": self._knowledge.get(gene, []),
        }
