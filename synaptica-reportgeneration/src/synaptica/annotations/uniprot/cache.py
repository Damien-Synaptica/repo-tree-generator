"""UniProt data cache.

Parses all UniProt XML files at startup and maintains three-level
caches for gene_info, features, and disease data.
"""

from pathlib import Path

from synaptica.annotations.uniprot.parser import parse_uniprot_xml
from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.file_io import read_gene_list
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.uniprot.cache")


class UniProtCache:
    """Three-level cache for UniProt data: gene_info, features, disease."""

    def __init__(self):
        self.gene_info = MemoryCache("uniprot_gene_info")
        self.features = MemoryCache("uniprot_features")
        self.disease = MemoryCache("uniprot_disease")
        self.sequences = MemoryCache("uniprot_sequences")
        self.subcellular = MemoryCache("uniprot_subcellular")
        self.synonyms = MemoryCache("uniprot_synonyms")

    def load(self, uniprot_path: str, gene_list_path: str) -> None:
        """Parse all UniProt XMLs and populate caches.

        Args:
            uniprot_path: Directory containing {GENE}.xml files.
            gene_list_path: Path to gene_list.csv.
        """
        base = Path(uniprot_path)
        gene_list = read_gene_list(gene_list_path)
        genes = gene_list["gene"].tolist()

        for gene in genes:
            xml_path = base / f"{gene}.xml"
            data = parse_uniprot_xml(str(xml_path))

            if data is None:
                logger.warning("No UniProt XML for %s", gene)
                continue

            self.gene_info.put(gene, data["gene_info"])
            self.features.put(gene, data["features"])
            self.disease.put(gene, data["disease"])
            self.sequences.put(gene, data["sequence"])
            self.subcellular.put(gene, data["subcellular_locations"])
            self.synonyms.put(gene, data["synonyms"])

        logger.info(
            "UniProt cache loaded: %d genes (info=%d, features=%d, disease=%d)",
            len(genes),
            self.gene_info.size,
            self.features.size,
            self.disease.size,
        )

    def get_features_at_position(self, gene: str, position: int) -> list[dict]:
        """Get all protein features overlapping a given residue position.

        Args:
            gene: Gene symbol.
            position: Protein position (1-based).

        Returns:
            List of feature dicts that overlap the position.
        """
        all_features = self.features.get(gene, [])
        matching = []

        for feat in all_features:
            start = feat.get("start")
            end = feat.get("end")

            if start is None or end is None:
                continue
            if start <= position <= end:
                matching.append(feat)

        return matching
