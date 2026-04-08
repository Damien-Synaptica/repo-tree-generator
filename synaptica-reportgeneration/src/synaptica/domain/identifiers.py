"""Biological database identifiers used throughout the pipeline."""

from dataclasses import dataclass


@dataclass(frozen=True)
class EnsemblIds:
    """Ensembl identifiers for a gene."""

    gene_id: str  # ENSG...
    transcript_id: str  # ENST... (MANE Select)
    protein_id: str  # ENSP...


@dataclass(frozen=True)
class VariantId:
    """Unique identifier for a missense variant."""

    gene: str
    ref_aa: str
    position: int
    alt_aa: str

    @property
    def label(self) -> str:
        """Human-readable label: e.g. SCN1A_R_582_C"""
        return f"{self.gene}_{self.ref_aa}_{self.position}_{self.alt_aa}"

    @property
    def hgvs_protein(self) -> str:
        """HGVS-style protein notation: e.g. p.Arg582Cys"""
        from synaptica.utils.validators import AMINO_ACID_1TO3

        ref3 = AMINO_ACID_1TO3.get(self.ref_aa, self.ref_aa)
        alt3 = AMINO_ACID_1TO3.get(self.alt_aa, self.alt_aa)
        return f"p.{ref3}{self.position}{alt3}"


@dataclass(frozen=True)
class ClinVarAccession:
    """A ClinVar SCV submission accession."""

    accession: str
    clinical_significance: str
    review_status: str
    submitter: str
    submission_date: str


@dataclass(frozen=True)
class PubMedId:
    """A PubMed identifier."""

    pmid: str

    def __str__(self) -> str:
        return self.pmid
