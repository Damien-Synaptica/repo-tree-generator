# JSON Output Schema

Each variant produces an `annotations.json` at:
```
{synaptica_path}/{gene}/{gene}_{refAA}_{pos}_{altAA}/annotations.json
```

## Top-Level Structure

```json
{
  "variant_overview": {
    "gene_info": {
      "full_name": "Sodium channel protein type 1 subunit alpha",
      "coordinate": "chr2:166,848,284",
      "exon": "12/26",
      "dbsnp": "rs121917911",
      "allele_frequency": 0.00001,
      "coding_change": "c.1744C>T"
    },
    "identifiers": {
      "ensembl_gene": "ENSG00000144285",
      "ensembl_transcript": "ENST00000303395",
      "ensembl_protein": "ENSP00000303540",
      "uniprot": "P35498",
      "reference_genome": "GRCh38"
    },
    "function": "Protein function description..."
  },

  "variant_literature": {
    "litvar_pmids": ["12345678", "23456789"],
    "vep_pmids": [],
    "uniprot_pmids": [],
    "functional_study_pmids": []
  },

  "associated_diseases": {
    "vep_phenotypes": [],
    "omim": [],
    "orphanet": []
  },

  "residue_impact": {
    "blosum62": -3,
    "grantham": 180,
    "miyata": 2.54,
    "sneath": 32
  },

  "pathogenicity_predictions": {
    "alphamissense": {"score": 0.95, "label": "pathogenic"},
    "mutation_assessor": {"score": 0.89},
    "sift": {"score": 0.001, "label": "deleterious"},
    "cadd_phred": 34.0,
    "polyphen": {"score": 0.999, "label": "probably_damaging"},
    "revel": {"score": 0.92}
  },

  "functional_impact": {
    "bosselman": {"lof_prob": 0.85, "gof_prob": 0.12},
    "mission": {"gof_probability": 0.15},
    "literature": {"net_change": "LOF", "pmids": ["34567890"]}
  },

  "gene_disease_overview": {
    "orphanet": [],
    "omim": [],
    "diseases_db": {
      "textmining": [],
      "knowledge": []
    },
    "clingen": {
      "validity": [],
      "actionability": []
    }
  },

  "related_variants": {
    "structural_neighbors": [],
    "domain_variants": [],
    "position_variants": []
  },

  "treatment": {
    "treatment_history": [],
    "effective_treatments": [],
    "clinical_outcomes": []
  },

  "drugs": {
    "iuphar_interactions": []
  },

  "expression": {
    "tissue_expression": {},
    "brain_expression": {},
    "svg_paths": {
      "tissue_svg": "figures/tissue_expression.svg",
      "brain_svg": "figures/brain_expression.svg"
    }
  },

  "subcellular": {
    "locations": [],
    "svg_path": "figures/subcellular.svg"
  }
}
```

## Field Reference

### pathogenicity_predictions

| Predictor | Scale | Threshold |
|-----------|-------|-----------|
| AlphaMissense | 0-1 | > 0.564 = ambiguous, > 0.564 = likely pathogenic |
| CADD (Phred) | 1-99 | > 20 = top 1%, > 30 = top 0.1% |
| REVEL | 0-1 | > 0.5 = likely pathogenic |
| SIFT | 0-1 | <= 0.05 = damaging |
| PolyPhen-2 | 0-1 | > 0.85 = probably damaging, > 0.15 = possibly damaging |
| MutationAssessor | 0-1 | higher = more functional impact |

### residue_impact

| Metric | Scale | Interpretation |
|--------|-------|----------------|
| BLOSUM62 | -4 to +11 | Negative = rare/disruptive substitution |
| Grantham | 5-215 | Higher = more physicochemically different |
| Miyata | 0.06-5.13 | Higher = more different (volume + polarity) |
| Sneath | 5-45 | Higher = more chemically different |

### related_variants

Each related variant includes:
- gene, position, ref_aa, alt_aa
- clinical_significance, review_status
- ClinVar accessions (SCV numbers)
- distance (angstroms, for structural neighbors)
- discovery_method: "structural", "domain", or "position"
