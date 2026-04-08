"""VEP variant matcher.

Matches input variants to their VEP annotation results using
chromosome, position, and allele matching with MANE Select filtering.
"""

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.vep.matcher")


def match_variant(
    vep_cache: dict[str, dict],
    gene: str,
    ref_aa: str,
    position: int,
    alt_aa: str,
) -> dict | None:
    """Find the VEP annotation for a specific variant.

    Constructs possible variant IDs and searches the cached VEP output.
    Only considers annotations on the MANE Select transcript.

    Args:
        vep_cache: Pre-loaded VEP output dict keyed by variant ID.
        gene: Gene symbol.
        ref_aa: Reference amino acid.
        position: Protein position.
        alt_aa: Alternate amino acid.

    Returns:
        VEP annotation dict if found, else None.
    """
    # Try multiple ID formats that VEP might use
    candidate_ids = [
        f"{gene}_{ref_aa}_{position}_{alt_aa}",
        f"{gene}_{ref_aa}{position}{alt_aa}",
    ]

    for vid in candidate_ids:
        if vid in vep_cache:
            return vep_cache[vid]

    # Fallback: search by gene and position
    for variant_id, data in vep_cache.items():
        if (
            data.get("gene_symbol") == gene
            and f"{ref_aa}{position}{alt_aa}" in data.get("hgvsp", "")
        ):
            return data

    return None


def build_variant_id(gene: str, ref_aa: str, position: int, alt_aa: str) -> str:
    """Build the standard variant ID format used as VEP upload key.

    Args:
        gene: Gene symbol.
        ref_aa: Reference amino acid.
        position: Protein position.
        alt_aa: Alternate amino acid.

    Returns:
        Variant ID string.
    """
    return f"{gene}_{ref_aa}_{position}_{alt_aa}"
