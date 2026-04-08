"""UniProt XML parser.

Parses downloaded UniProt XML files to extract gene details,
protein features, disease associations, and structural data.
"""

from pathlib import Path

from lxml import etree

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.uniprot.parser")

NS = {"up": "http://uniprot.org/uniprot"}


def parse_uniprot_xml(xml_path: str) -> dict | None:
    """Parse a single UniProt XML file for one gene.

    Args:
        xml_path: Path to {GENE}.xml.

    Returns:
        Dict with 'gene_info', 'features', 'disease', 'sequence',
        'subcellular_locations', 'pdb_ids', 'synonyms' keys.
        None if parsing fails.
    """
    path = Path(xml_path)
    if not path.exists():
        return None

    try:
        tree = etree.parse(str(path))
        root = tree.getroot()
    except etree.Error:
        logger.warning("Failed to parse UniProt XML: %s", path)
        return None

    entries = root.findall("up:entry", NS)
    if not entries:
        return None

    entry = entries[0]

    result = {
        "gene_info": _extract_gene_info(entry),
        "features": _extract_features(entry),
        "disease": _extract_diseases(entry),
        "sequence": _extract_sequence(entry),
        "subcellular_locations": _extract_subcellular(entry),
        "pdb_ids": _extract_pdb_ids(entry),
        "synonyms": _extract_synonyms(entry),
    }

    return result


def _extract_gene_info(entry) -> dict:
    """Extract gene identification and function information."""
    info = {}

    # Accession
    acc = entry.find("up:accession", NS)
    info["uniprot_accession"] = acc.text if acc is not None else ""

    # Protein name
    prot = entry.find(".//up:protein/up:recommendedName/up:fullName", NS)
    if prot is None:
        prot = entry.find(".//up:protein/up:submittedName/up:fullName", NS)
    info["full_name"] = prot.text if prot is not None else ""

    # Gene name
    gene = entry.find(".//up:gene/up:name[@type='primary']", NS)
    info["gene_name"] = gene.text if gene is not None else ""

    # Function
    for comment in entry.findall("up:comment[@type='function']", NS):
        text_el = comment.find("up:text", NS)
        if text_el is not None and text_el.text:
            info["function"] = text_el.text
            break

    # Cross-references for Ensembl IDs
    for dbref in entry.findall("up:dbReference[@type='Ensembl']", NS):
        for prop in dbref.findall("up:property", NS):
            ptype = prop.get("type", "")
            pval = prop.get("value", "")
            if ptype == "gene ID":
                info["ensembl_gene"] = pval
            elif ptype == "protein sequence ID":
                info["ensembl_protein"] = pval
        info.setdefault("ensembl_transcript", dbref.get("id", ""))

    return info


def _extract_features(entry) -> list[dict]:
    """Extract all protein features with positions."""
    features = []

    for feat in entry.findall("up:feature", NS):
        ftype = feat.get("type", "")
        fdesc = feat.get("description", "")

        location = feat.find("up:location", NS)
        start = end = None
        if location is not None:
            pos_el = location.find("up:position", NS)
            begin_el = location.find("up:begin", NS)
            end_el = location.find("up:end", NS)

            if pos_el is not None:
                start = end = _safe_int(pos_el.get("position"))
            else:
                if begin_el is not None:
                    start = _safe_int(begin_el.get("position"))
                if end_el is not None:
                    end = _safe_int(end_el.get("position"))

        features.append({
            "type": ftype,
            "description": fdesc,
            "start": start,
            "end": end,
        })

    return features


def _extract_diseases(entry) -> list[dict]:
    """Extract disease associations with OMIM/Orphanet cross-references."""
    diseases = []

    for comment in entry.findall("up:comment[@type='disease']", NS):
        disease = comment.find("up:disease", NS)
        if disease is None:
            continue

        name_el = disease.find("up:name", NS)
        desc_el = comment.find("up:text", NS)

        disease_entry = {
            "name": name_el.text if name_el is not None else "",
            "description": desc_el.text if desc_el is not None else "",
            "mim": "",
            "orphanet": "",
        }

        for dbref in disease.findall("up:dbReference", NS):
            db_type = dbref.get("type", "")
            db_id = dbref.get("id", "")
            if db_type == "MIM":
                disease_entry["mim"] = db_id
            elif db_type == "Orphanet":
                disease_entry["orphanet"] = db_id

        diseases.append(disease_entry)

    return diseases


def _extract_sequence(entry) -> dict:
    """Extract the canonical protein sequence."""
    seq_el = entry.find("up:sequence", NS)
    if seq_el is not None and seq_el.text:
        seq = seq_el.text.replace("\n", "").replace(" ", "")
        return {"sequence": seq, "length": len(seq)}
    return {"sequence": "", "length": 0}


def _extract_subcellular(entry) -> list[str]:
    """Extract subcellular location terms."""
    locations = []

    for comment in entry.findall("up:comment[@type='subcellular location']", NS):
        for loc in comment.findall(".//up:location", NS):
            if loc.text:
                locations.append(loc.text.strip())

    return locations


def _extract_pdb_ids(entry) -> list[str]:
    """Extract PDB cross-reference IDs."""
    pdb_ids = []
    for dbref in entry.findall("up:dbReference[@type='PDB']", NS):
        pdb_id = dbref.get("id", "")
        if pdb_id:
            pdb_ids.append(pdb_id)
    return pdb_ids


def _extract_synonyms(entry) -> list[str]:
    """Extract gene name synonyms."""
    synonyms = []
    for name in entry.findall(".//up:gene/up:name", NS):
        if name.text and name.get("type") != "primary":
            synonyms.append(name.text)
    return synonyms


def _safe_int(value: str | None) -> int | None:
    """Safely convert a string to int."""
    if value is None:
        return None
    try:
        return int(value)
    except (ValueError, TypeError):
        return None
