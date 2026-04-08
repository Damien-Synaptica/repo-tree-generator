"""Domain co-location variant discovery.

Identifies ClinVar variants within the same protein domain/region
as the query variant position.
"""

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.related_variants.domain")


def find_domain_variants(
    features: list[dict],
    position: int,
    gene_clinvar: dict[int, list[dict]],
) -> list[dict]:
    """Find ClinVar variants co-located in the same protein domain.

    Args:
        features: UniProt protein features for the gene.
        position: Query protein position.
        gene_clinvar: ClinVar variants grouped by position for this gene.

    Returns:
        List of related variant dicts with domain context.
    """
    # Find which domains/regions contain the query position
    containing_domains = []
    for feat in features:
        ftype = feat.get("type", "")
        if ftype not in ("domain", "region of interest", "transmembrane region",
                         "zinc finger region", "repeat"):
            continue

        start = feat.get("start")
        end = feat.get("end")
        if start is None or end is None:
            continue

        if start <= position <= end:
            containing_domains.append(feat)

    if not containing_domains:
        return []

    # Find all ClinVar variants within the same domains
    domain_variants = []

    for domain in containing_domains:
        d_start = domain["start"]
        d_end = domain["end"]

        for pos, variants in gene_clinvar.items():
            if pos == position:
                continue
            if d_start <= pos <= d_end:
                for var in variants:
                    domain_variants.append({
                        **var,
                        "discovery_method": "domain",
                        "domain_type": domain.get("type", ""),
                        "domain_description": domain.get("description", ""),
                        "domain_start": d_start,
                        "domain_end": d_end,
                    })

    return domain_variants
