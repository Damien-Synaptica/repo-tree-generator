"""ClinVar XML parser.

Parses the ClinVar XML release, filtering to only genes in the
Synaptica gene list, and extracts variant and accession data.
"""

import gzip
import re
from pathlib import Path

from lxml import etree

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.clinvar.parser")


def parse_clinvar_xml(xml_path: str, gene_set: set[str]) -> tuple[list[dict], list[dict]]:
    """Parse ClinVar XML and extract variants for Synaptica genes.

    Uses iterative parsing to handle the large XML file without
    loading it entirely into memory.

    Args:
        xml_path: Path to ClinVarVariationRelease.xml.gz.
        gene_set: Set of gene symbols to filter for.

    Returns:
        Tuple of (variants, accessions) lists.
    """
    path = Path(xml_path)
    if not path.exists():
        logger.warning("ClinVar XML not found: %s", path)
        return [], []

    variants = []
    accessions = []
    count = 0

    open_func = gzip.open if str(path).endswith(".gz") else open

    context = etree.iterparse(
        open_func(str(path), "rb"),
        events=("end",),
        tag="VariationArchive",
    )

    for event, elem in context:
        count += 1
        if count % 100000 == 0:
            logger.info("Processed %d ClinVar variations...", count)

        variation_id = elem.get("VariationID", "")

        # Find gene symbol
        gene = _extract_gene(elem)
        if not gene or gene not in gene_set:
            elem.clear()
            continue

        # Extract variant info
        var_data = _extract_variant(elem, variation_id, gene)
        if var_data:
            variants.append(var_data)

        # Extract SCV accessions
        for scv in _extract_accessions(elem, variation_id):
            accessions.append(scv)

        elem.clear()

    logger.info(
        "Parsed ClinVar: %d total variations, %d matching variants, %d accessions",
        count, len(variants), len(accessions),
    )
    return variants, accessions


def _extract_gene(elem) -> str:
    """Extract gene symbol from a VariationArchive element."""
    for gene_el in elem.iter("Gene"):
        symbol = gene_el.get("Symbol", "")
        if symbol:
            return symbol
    return ""


def _extract_variant(elem, variation_id: str, gene: str) -> dict | None:
    """Extract variant data from a VariationArchive element."""
    name = elem.get("VariationName", "")
    variation_type = elem.get("VariationType", "")

    # Parse protein change from name (e.g., "NM_001165963.4(SCN1A):c.1744C>T (p.Arg582Cys)")
    protein_change = ""
    position = None
    ref_aa = ""
    alt_aa = ""

    prot_match = re.search(r"p\.([A-Z][a-z]{2})(\d+)([A-Z][a-z]{2})", name)
    if prot_match:
        from synaptica.utils.validators import AMINO_ACID_3TO1

        ref_3 = prot_match.group(1)
        pos_str = prot_match.group(2)
        alt_3 = prot_match.group(3)
        ref_aa = AMINO_ACID_3TO1.get(ref_3, "")
        alt_aa = AMINO_ACID_3TO1.get(alt_3, "")
        position = int(pos_str) if pos_str.isdigit() else None
        protein_change = f"p.{ref_3}{pos_str}{alt_3}"

    # Clinical significance
    clin_sig = ""
    review_status = ""
    last_evaluated = ""

    for interp in elem.iter("Interpretation"):
        desc = interp.find("Description")
        if desc is not None and desc.text:
            clin_sig = desc.text
        last_eval = interp.get("DateLastEvaluated", "")
        if last_eval:
            last_evaluated = last_eval

    for review in elem.iter("ReviewStatus"):
        if review.text:
            review_status = review.text
            break

    return {
        "variation_id": variation_id,
        "gene": gene,
        "name": name,
        "protein_change": protein_change,
        "position": position,
        "ref_aa": ref_aa,
        "alt_aa": alt_aa,
        "clinical_significance": clin_sig,
        "review_status": review_status,
        "last_evaluated": last_evaluated,
        "variation_type": variation_type,
    }


def _extract_accessions(elem, variation_id: str) -> list[dict]:
    """Extract SCV accession data from a VariationArchive element."""
    accessions = []

    for scv in elem.iter("ClinicalAssertion"):
        acc_id = scv.get("ID", "")

        # Find SCV accession number
        accession = ""
        for acc_el in scv.iter("ClinVarAccession"):
            accession = acc_el.get("Accession", "")
            break

        clin_sig = ""
        for interp in scv.iter("Interpretation"):
            desc = interp.find("Description")
            if desc is not None and desc.text:
                clin_sig = desc.text
                break

        review_status = ""
        for review in scv.iter("ReviewStatus"):
            if review.text:
                review_status = review.text
                break

        submitter = ""
        submission_date = ""
        for sub in scv.iter("ClinVarSubmissionID"):
            submitter = sub.get("submitter", "")
            submission_date = sub.get("submitterDate", "")
            break

        if accession:
            accessions.append({
                "variation_id": variation_id,
                "accession": accession,
                "clinical_significance": clin_sig,
                "review_status": review_status,
                "submitter": submitter,
                "submission_date": submission_date,
            })

    return accessions
