"""Input validation utilities for variant and gene parameters."""

import re

STANDARD_AMINO_ACIDS = set("ACDEFGHIKLMNPQRSTVWY")

AMINO_ACID_3TO1 = {
    "Ala": "A", "Arg": "R", "Asn": "N", "Asp": "D", "Cys": "C",
    "Gln": "Q", "Glu": "E", "Gly": "G", "His": "H", "Ile": "I",
    "Leu": "L", "Lys": "K", "Met": "M", "Phe": "F", "Pro": "P",
    "Ser": "S", "Thr": "T", "Trp": "W", "Tyr": "Y", "Val": "V",
}

AMINO_ACID_1TO3 = {v: k for k, v in AMINO_ACID_3TO1.items()}


def validate_amino_acid(aa: str) -> bool:
    """Check that a string is a valid single-letter amino acid code."""
    return len(aa) == 1 and aa.upper() in STANDARD_AMINO_ACIDS


def validate_position(position: int) -> bool:
    """Check that a protein position is a positive integer."""
    return isinstance(position, int) and position > 0


def validate_gene_name(gene: str) -> bool:
    """Check that a gene name follows HGNC conventions (alphanumeric + hyphens)."""
    return bool(re.match(r"^[A-Z][A-Z0-9\-]+$", gene.upper()))


def validate_variant_input(gene: str, ref_aa: str, position: int, alt_aa: str) -> list[str]:
    """Validate a full variant specification. Returns a list of error messages (empty if valid)."""
    errors = []
    if not validate_gene_name(gene):
        errors.append(f"Invalid gene name: {gene}")
    if not validate_amino_acid(ref_aa):
        errors.append(f"Invalid reference amino acid: {ref_aa}")
    if not validate_amino_acid(alt_aa):
        errors.append(f"Invalid alternate amino acid: {alt_aa}")
    if not validate_position(position):
        errors.append(f"Invalid position: {position}")
    if ref_aa.upper() == alt_aa.upper():
        errors.append(f"Reference and alternate amino acids are identical: {ref_aa}")
    return errors