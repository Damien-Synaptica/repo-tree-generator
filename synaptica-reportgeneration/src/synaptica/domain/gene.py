"""Gene domain model."""

from dataclasses import dataclass, field

from synaptica.domain.identifiers import EnsemblIds


@dataclass
class Gene:
    """Represents a gene in the Synaptica panel."""

    symbol: str  # HGNC gene symbol (e.g. SCN1A)
    ensembl: EnsemblIds  # Ensembl gene/transcript/protein IDs
    pdb_ids: list[str] = field(default_factory=list)  # PDB structure identifiers

    # Populated from UniProt after cache load
    full_name: str = ""  # Full protein name
    function: str = ""  # Protein function description
    uniprot_accession: str = ""  # UniProt accession (e.g. P35498)
    synonyms: list[str] = field(default_factory=list)
    sequence: str = ""  # Canonical protein sequence
    sequence_length: int = 0

    @classmethod
    def from_gene_list_row(cls, row: dict) -> "Gene":
        """Create a Gene from a gene_list.csv row."""
        ensembl = EnsemblIds(
            gene_id=row["ENSG"],
            transcript_id=row["ENST"],
            protein_id=row["ENSP"],
        )
        pdb_ids = []
        if row.get("PDB"):
            pdb_ids = [p.strip() for p in str(row["PDB"]).split(",") if p.strip()]
        return cls(
            symbol=row["gene"],
            ensembl=ensembl,
            pdb_ids=pdb_ids,
        )
