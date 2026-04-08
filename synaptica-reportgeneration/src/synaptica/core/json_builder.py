"""JSON builder -- transforms flat module outputs into the canonical annotation schema.

Takes the raw dict of {module_name: module_output} from the master annotator
and assembles it into the structured annotations.json format documented in
PIPELINE.md section 12.
"""


def build_annotation_json(module_results: dict) -> dict:
    """Transform module outputs into the canonical JSON schema.

    Args:
        module_results: Dict keyed by module name (e.g. "vep", "uniprot")
                        with each value being that module's annotation dict.

    Returns:
        Structured annotation dict matching the output JSON schema.
    """
    vep = module_results.get("vep", {})
    uniprot = module_results.get("uniprot", {})
    clinvar = module_results.get("clinvar", {})
    residue = module_results.get("residue_impact", {})
    functional = module_results.get("functional_impact", {})
    related = module_results.get("related_variants", {})
    drugs = module_results.get("drugs", {})
    expression = module_results.get("expression", {})
    subcellular = module_results.get("subcellular", {})
    diseases = module_results.get("diseases", {})
    clingen = module_results.get("clingen", {})
    litvar = module_results.get("litvar", {})
    treatment = module_results.get("treatment", {})
    medgen = module_results.get("medgen", {})
    hpo = module_results.get("hpo", {})
    pdb = module_results.get("pdb", {})
    clinical_trials = module_results.get("clinical_trials", {})

    # Extract gene info from uniprot module
    gene_info = uniprot.get("gene_info", {})
    features = uniprot.get("features_at_position", [])
    disease_associations = uniprot.get("disease_associations", [])

    return {
        "variant_overview": {
            "gene_info": {
                "full_name": gene_info.get("full_name", ""),
                "coordinate": vep.get("chromosome", ""),
                "exon": vep.get("exon", ""),
                "dbsnp": vep.get("rsid", ""),
                "allele_frequency": vep.get("gnomad_af"),
                "coding_change": vep.get("hgvsc", ""),
            },
            "identifiers": {
                "ensembl_gene": gene_info.get("ensembl_gene", ""),
                "ensembl_transcript": gene_info.get("ensembl_transcript", ""),
                "ensembl_protein": gene_info.get("ensembl_protein", ""),
                "uniprot": gene_info.get("uniprot_accession", ""),
                "reference_genome": "GRCh38",
            },
            "function": gene_info.get("function", ""),
            "protein_features": features,
        },
        "variant_literature": {
            "litvar_pmids": litvar.get("pmids", []),
            "vep_pmids": vep.get("pmids", []),
            "uniprot_pmids": gene_info.get("pmids", []),
            "functional_study_pmids": functional.get("literature", {}).get("pmids", []),
        },
        "associated_diseases": {
            "vep_phenotypes": vep.get("phenotypes", []),
            "omim": _extract_omim(disease_associations),
            "orphanet": _extract_orphanet(disease_associations),
        },
        "residue_impact": {
            "blosum62": residue.get("blosum62"),
            "grantham": residue.get("grantham"),
            "miyata": residue.get("miyata"),
            "sneath": residue.get("sneath"),
        },
        "pathogenicity_predictions": {
            "alphamissense": {
                "score": vep.get("alphamissense"),
                "label": _am_label(vep.get("alphamissense")),
            },
            "mutation_assessor": {"score": vep.get("mutation_assessor")},
            "sift": {
                "score": vep.get("sift"),
                "label": _sift_label(vep.get("sift")),
            },
            "cadd_phred": vep.get("cadd_phred"),
            "polyphen": {
                "score": vep.get("polyphen"),
                "label": _polyphen_label(vep.get("polyphen")),
            },
            "revel": {"score": vep.get("revel")},
        },
        "functional_impact": {
            #"bosselman": functional.get("score", {}),
            #"mission": functional.get("mission", {}),
            "bosselmann": functional.get('bosselmann').get('score', {}),
            "mission": functional.get('mission').get('gof_probability', {}),
            "literature": functional.get("literature", {}),
        },
        "gene_disease_overview": {
            "orphanet": _extract_orphanet(disease_associations),
            "omim": _extract_omim(disease_associations),
            "diseases_db": {
                "textmining": diseases.get("textmining", []),
                "knowledge": diseases.get("knowledge", []),
            },
            "clingen": {
                "validity": clingen.get("validity", []),
                "actionability": clingen.get("actionability", {}),
            },
        },
        "clinvar": clinvar,
        "related_variants": {
            "structural_neighbors": related.get("structural_neighbors", []),
            "domain_variants": related.get("domain_variants", []),
            "position_variants": related.get("position_variants", []),
        },
        "treatment": treatment,
        "drugs": {
            "iuphar_interactions": drugs.get("iuphar_interactions", []),
        },
        "expression": expression,
        "subcellular": subcellular,
        "medgen": medgen,
        "hpo": hpo,
        "pdb": pdb,
        "clinical_trials": clinical_trials,
    }


def _extract_omim(diseases: list[dict]) -> list[dict]:
    """Extract OMIM entries from UniProt disease associations."""
    return [d for d in diseases if d.get("mim")]


def _extract_orphanet(diseases: list[dict]) -> list[dict]:
    """Extract Orphanet entries from UniProt disease associations."""
    return [d for d in diseases if d.get("orpha")]


def _am_label(score) -> str:
    """AlphaMissense classification label."""
    if score is None:
        return ""
    if score >= 0.564:
        return "likely_pathogenic" if score < 0.773 else "pathogenic"
    return "benign"


def _sift_label(score) -> str:
    """SIFT classification label."""
    if score is None:
        return ""
    return "deleterious" if score <= 0.05 else "tolerated"


def _polyphen_label(score) -> str:
    """PolyPhen-2 classification label."""
    if score is None:
        return ""
    if score > 0.85:
        return "probably_damaging"
    if score > 0.15:
        return "possibly_damaging"
    return "benign"
