"""Related variants discovery annotation service.

Discovers ClinVar-reported variants that are structurally proximate,
within the same protein domain, or at the same amino acid position.
Supports ACMG criteria PM5 and PP2.
"""

from synaptica.annotations.clinvar.cache import load_clinvar_cache
from synaptica.annotations.related_variants.domain import find_domain_variants
from synaptica.annotations.related_variants.structural import (
    find_structural_neighbors,
    load_aan_graphs,
)
from synaptica.annotations.uniprot.cache import UniProtCache
from synaptica.annotations.uniprot.parser import parse_uniprot_xml
from synaptica.utils.file_io import read_gene_list
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.related_variants")


class RelatedVariantsService:
    """Annotation module for related variant discovery."""

    name = "related_variants"

    def __init__(self, config: dict):
        self.config = config

        gene_list = read_gene_list(config["gene_list_path"])
        genes = gene_list["gene"].tolist()

        # Load AAN graphs for structural neighbor discovery
        self._aan_cache = load_aan_graphs(config["aan_directory"], genes)

        # Load ClinVar variants for all genes
        self._clinvar_cache, self._protein_cache = load_clinvar_cache(config["clinvar_path"], genes)

        # Load UniProt features for domain discovery
        self._features_cache = {}
        from pathlib import Path

        uniprot_path = Path(config["uniprot_path"])
        for gene in genes:
            xml_path = uniprot_path / f"{gene}.xml"
            data = parse_uniprot_xml(str(xml_path))
            if data:
                self._features_cache[gene] = data["features"]

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Discover related variants via three methods."""
        gene_clinvar = self._clinvar_cache.get(gene, {})

        # 1. Structural neighbors via AAN
        structural = []
        neighbor_positions = find_structural_neighbors(self._aan_cache, gene, position)
        for pos in neighbor_positions:
            for var in gene_clinvar.get(pos, []):
                structural.append({**var, "discovery_method": "structural"})

        # 2. Domain co-location
        features = self._features_cache.get(gene, [])
        domain = find_domain_variants(features, position, gene_clinvar)

        # 3. Same position (different amino acid substitution -- PM5)
        position_variants = []
        for var in gene_clinvar.get(position, []):
            if var.get("ref_aa") != ref_aa or var.get("alt_aa") != alt_aa:
                position_variants.append({**var, "discovery_method": "position"})

        return {
            "structural_neighbors": structural,
            "domain_variants": domain,
            "position_variants": position_variants,
        }
