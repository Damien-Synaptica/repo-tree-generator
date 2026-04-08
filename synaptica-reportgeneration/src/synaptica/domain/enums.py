"""Enumerations for the Synaptica domain model."""

from enum import Enum


class RunType(str, Enum):
    """Variant type for pipeline processing."""

    SNV = "SNV"
    DNV = "DNV"
    TNV = "TNV"


class ClinicalSignificance(str, Enum):
    """ClinVar clinical significance classifications."""

    PATHOGENIC = "Pathogenic"
    LIKELY_PATHOGENIC = "Likely pathogenic"
    UNCERTAIN = "Uncertain significance"
    LIKELY_BENIGN = "Likely benign"
    BENIGN = "Benign"
    CONFLICTING = "Conflicting classifications"
    NOT_PROVIDED = "Not provided"
    RISK_FACTOR = "Risk factor"
    DRUG_RESPONSE = "Drug response"


class ConsequenceType(str, Enum):
    """VEP variant consequence types."""

    MISSENSE = "missense_variant"
    SYNONYMOUS = "synonymous_variant"
    STOP_GAINED = "stop_gained"
    STOP_LOST = "stop_lost"
    START_LOST = "start_lost"
    FRAMESHIFT = "frameshift_variant"
    INFRAME_INSERTION = "inframe_insertion"
    INFRAME_DELETION = "inframe_deletion"


class FunctionalEffect(str, Enum):
    """Functional impact classification."""

    LOSS_OF_FUNCTION = "LOF"
    GAIN_OF_FUNCTION = "GOF"
    NEUTRAL = "neutral"


class RelatedVariantMethod(str, Enum):
    """Discovery method for related variants."""

    STRUCTURAL = "structural"
    DOMAIN = "domain"
    POSITION = "position"


class ClinGenValidity(str, Enum):
    """ClinGen gene-disease validity classifications."""

    DEFINITIVE = "Definitive"
    STRONG = "Strong"
    MODERATE = "Moderate"
    LIMITED = "Limited"
    DISPUTED = "Disputed"
    REFUTED = "Refuted"
    NO_KNOWN = "No Known Disease Relationship"


class DrugActionType(str, Enum):
    """IUPHAR drug action types."""

    AGONIST = "agonist"
    ANTAGONIST = "antagonist"
    INHIBITOR = "inhibitor"
    MODULATOR = "modulator"
    BLOCKER = "blocker"
    ACTIVATOR = "activator"
