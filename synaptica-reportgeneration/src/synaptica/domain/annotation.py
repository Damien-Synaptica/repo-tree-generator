"""Annotation result model -- the assembled output for a single variant."""

from dataclasses import dataclass, field


@dataclass
class PathogenicityScores:
    """Pathogenicity prediction scores from VEP plugins."""

    alphamissense: float | None = None
    alphamissense_label: str = ""
    cadd_phred: float | None = None
    revel: float | None = None
    sift: float | None = None
    sift_label: str = ""
    polyphen: float | None = None
    polyphen_label: str = ""
    mutation_assessor: float | None = None


@dataclass
class ResidueImpact:
    """Amino acid substitution distance metrics."""

    blosum62: float | None = None
    grantham: float | None = None
    miyata: float | None = None
    sneath: float | None = None


@dataclass
class FunctionalImpact:
    """GOF/LOF predictions from three sources."""

    bosselman_lof: float | None = None
    bosselman_gof: float | None = None
    mission_gof: float | None = None
    literature_effect: str = ""
    literature_pmids: list[str] = field(default_factory=list)


@dataclass
class VariantAnnotation:
    """Complete annotation result for a single variant.

    This maps to the top-level structure of annotations.json.
    """

    # Variant overview
    gene_info: dict = field(default_factory=dict)
    identifiers: dict = field(default_factory=dict)
    function: str = ""

    # Scores and predictions
    pathogenicity: PathogenicityScores = field(default_factory=PathogenicityScores)
    residue_impact: ResidueImpact = field(default_factory=ResidueImpact)
    functional_impact: FunctionalImpact = field(default_factory=FunctionalImpact)

    # Disease and clinical data
    associated_diseases: dict = field(default_factory=dict)
    gene_disease_overview: dict = field(default_factory=dict)
    clinvar: dict = field(default_factory=dict)
    clingen: dict = field(default_factory=dict)

    # Related variants
    related_variants: dict = field(default_factory=dict)

    # Literature
    variant_literature: dict = field(default_factory=dict)

    # Treatment
    treatment: dict = field(default_factory=dict)

    # Drugs
    drugs: dict = field(default_factory=dict)

    # Expression & localization
    expression: dict = field(default_factory=dict)
    subcellular: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Serialize the annotation to the JSON output schema."""
        return {
            "variant_overview": {
                "gene_info": self.gene_info,
                "identifiers": self.identifiers,
                "function": self.function,
            },
            "variant_literature": self.variant_literature,
            "associated_diseases": self.associated_diseases,
            "residue_impact": {
                "blosum62": self.residue_impact.blosum62,
                "grantham": self.residue_impact.grantham,
                "miyata": self.residue_impact.miyata,
                "sneath": self.residue_impact.sneath,
            },
            "pathogenicity_predictions": {
                "alphamissense": {
                    "score": self.pathogenicity.alphamissense,
                    "label": self.pathogenicity.alphamissense_label,
                },
                "mutation_assessor": {"score": self.pathogenicity.mutation_assessor},
                "sift": {
                    "score": self.pathogenicity.sift,
                    "label": self.pathogenicity.sift_label,
                },
                "cadd_phred": self.pathogenicity.cadd_phred,
                "polyphen": {
                    "score": self.pathogenicity.polyphen,
                    "label": self.pathogenicity.polyphen_label,
                },
                "revel": {"score": self.pathogenicity.revel},
            },
            "functional_impact": {
                "bosselman": {
                    "lof_prob": self.functional_impact.bosselman_lof,
                    "gof_prob": self.functional_impact.bosselman_gof,
                },
                "mission": {"gof_probability": self.functional_impact.mission_gof},
                "literature": {
                    "net_change": self.functional_impact.literature_effect,
                    "pmids": self.functional_impact.literature_pmids,
                },
            },
            "gene_disease_overview": self.gene_disease_overview,
            "related_variants": self.related_variants,
            "treatment": self.treatment,
            "drugs": self.drugs,
            "expression": self.expression,
            "subcellular": self.subcellular,
        }
