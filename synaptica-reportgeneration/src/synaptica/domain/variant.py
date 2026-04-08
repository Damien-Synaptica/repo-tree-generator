"""Variant domain model."""

from dataclasses import dataclass, field

from synaptica.domain.enums import ConsequenceType, RunType
from synaptica.domain.identifiers import VariantId


@dataclass
class Variant:
    """Represents a single missense variant to be annotated."""

    id: VariantId
    run_type: RunType = RunType.SNV

    # VEP-derived fields (populated during annotation)
    consequence: ConsequenceType | None = None
    hgvs_coding: str = ""
    hgvs_protein: str = ""
    exon: str = ""
    rsid: str = ""
    gnomad_af: float | None = None
    chromosome: str = ""
    genomic_position: int | None = None

    @property
    def gene(self) -> str:
        return self.id.gene

    @property
    def ref_aa(self) -> str:
        return self.id.ref_aa

    @property
    def position(self) -> int:
        return self.id.position

    @property
    def alt_aa(self) -> str:
        return self.id.alt_aa

    @property
    def label(self) -> str:
        return self.id.label


@dataclass
class RelatedVariant:
    """A ClinVar variant discovered as structurally or functionally related."""

    gene: str
    position: int
    ref_aa: str
    alt_aa: str
    clinical_significance: str
    review_status: str
    accessions: list[dict] = field(default_factory=list)
    distance: float | None = None  # angstroms (structural) or None
    discovery_method: str = ""  # structural / domain / position
