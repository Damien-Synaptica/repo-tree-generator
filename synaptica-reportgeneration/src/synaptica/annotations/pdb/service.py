"""PDB structure annotation service.

Provides PDB structure availability information for genes
in the pipeline.
"""

from pathlib import Path

from synaptica.utils.file_io import read_gene_list
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.pdb")


class PDBService:
    """Annotation module for PDB structure data."""

    name = "pdb"

    def __init__(self, config: dict):
        self.config = config
        self._pdb_dir = Path(config["pdb_directory"])
        self._gene_to_uniprot = self._load_gene_mapping(config.get("gene_list_path", ""))

    def _load_gene_mapping(self, gene_list_path: str) -> dict[str, str]:
        """Load gene symbol to UniProt ID mapping."""
        if not gene_list_path:
            return {}
        try:
            df = read_gene_list(Path(gene_list_path))
            return dict(zip(df["gene"], df["UniProtID"]))
        except Exception:
            return {}

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return PDB structure availability for the gene.

        PDB structures are primarily used by the related_variants module
        for amino acid network construction. This service reports which
        structures are available locally.
        """
        structures = []

        uniprot_id = self._gene_to_uniprot.get(gene)
        if uniprot_id and self._pdb_dir.exists():
            for ext in ["pdb", "cif"]:
                pdb_file = self._pdb_dir / f"AF-{uniprot_id}-F1-model_v4.{ext}"
                if pdb_file.exists():
                    structures.append(
                        {
                            "file": pdb_file.name,
                            "path": str(pdb_file),
                        }
                    )

        return {
            "available_structures": structures,
            "count": len(structures),
        }
