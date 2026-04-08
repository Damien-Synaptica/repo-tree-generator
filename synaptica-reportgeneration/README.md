# Synaptica ReportGeneration

A comprehensive bioinformatics pipeline for generating clinically relevant genetic variant annotation reports. The system processes **single nucleotide variants (SNVs)** -- along with double and triple nucleotide variants (DNVs/TNVs) -- across a curated panel of epilepsy-related ion channel genes, producing structured JSON annotation files that integrate data from **18 external biological databases** and prediction tools.

Designed to support clinical variant interpretation following the **ACMG-AMP** (American College of Medical Genetics and Genomics / Association for Molecular Pathology) standards and guidelines.

---

## What It Does

1. Takes a curated list of epilepsy-related ion channel genes
2. Generates **all possible missense variants** for each gene from coding sequences
3. Runs each variant through **Ensembl VEP** with 6 pathogenicity plugins (AlphaMissense, CADD, REVEL, SIFT, PolyPhen-2, MutationAssessor)
4. Annotates each variant with protein features, disease associations, structural context, drug interactions, expression data, literature references, and clinical trial connections
5. Outputs a structured `annotations.json` per variant, organized as `{gene}/{gene}_{refAA}_{pos}_{altAA}/`
6. Post-processes outputs to extract PMIDs, compute coverage statistics, and compress for storage

---

## Quick Start

### Prerequisites

- Python 3.8+
- Linux (tested on Ubuntu/Debian)
- Ensembl VEP (local installation) or internet access for REST API
- Chrome + ChromeDriver (for ClinicalTrials.gov downloads)
- Shared NFS mount at `/mnt/data/ReportDatabase/` (or configured equivalent)
- 8-16 GB RAM (for in-memory caches)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd synaptica-reportgeneration

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Or install as a package
pip install -e .

# Copy and configure environment
cp .env.example .env
```

### Initial Setup

```bash
# 1. Check paths are configured
synaptica check

# 2. Update all databases
synaptica update

# 3. Generate AAN files (optional, for related variants)
synaptica update aan

# 4. Test with single variant
synaptica variant --gene-name SCN1A --original-aa R --position 1924 --substituted-aa C
```

---

## Commands

### Single Variant Annotation

Annotate a single amino acid substitution:

```bash
synaptica variant \
    --gene-name SCN1A \
    --original-aa R \
    --position 1924 \
    --substituted-aa C
```

**Arguments:**

| Argument | Required | Description |
|----------|----------|-------------|
| `--gene-name` | Yes | Gene symbol (e.g., SCN1A, CACNA1A) |
| `--original-aa` | Yes | Reference amino acid (single letter) |
| `--position` | Yes | Protein position (1-based) |
| `--substituted-aa` | Yes | Alternate amino acid (single letter) |

**Examples:**

```bash
# SCN1A R1924C (Dravet syndrome hotspot)
synaptica variant --gene-name SCN1A --original-aa R --position 1924 --substituted-aa C

# CACNA1A R1924H
synaptica variant --gene-name CACNA1A --original-aa R --position 1924 --substituted-aa H
```

---

### Batch Processing

Run annotation across all genes in the gene list:

```bash
# Full batch (all genes, all variant types)
synaptica batch

# Test mode (first 10 genes)
synaptica batch --test

# Test with custom number of genes
synaptica batch --test --test-number 5

# Process specific variant type
synaptica batch --run-type SNV   # Single nucleotide variants
synaptica batch --run-type DNV   # Dinucleotide variants
synaptica batch --run-type TNV   # Trinucleotide variants

# Skip to specific gene
synaptica batch --jump-to SCN1A

# Resume from checkpoint
synaptica batch --resume

# Combine options
synaptica batch --test --run-type SNV --resume
```

**Arguments:**

| Argument | Default | Description |
|----------|---------|-------------|
| `--run-type` | SNV | Variant type: SNV, DNV, or TNV |
| `--test` | False | Run in test mode (limited genes) |
| `--test-number` | 10 | Number of genes in test mode |
| `--jump-to` | None | Skip to specific gene by name |
| `--resume` | False | Resume from last checkpoint |

---

### Database Updates

Update external biological databases:

```bash
# Update all databases
synaptica update

# Update specific sources
synaptica update iuphar clingen hpo

# List all available sources
synaptica update --list

# Skip large downloads (clinvar, clinical_trials, litvar)
synaptica update --skip-large
```

#### Available Data Sources

| Source | Size | Description |
|--------|------|-------------|
| `iuphar` | | IUPHAR/BPS Guide to Pharmacology drug-target interactions |
| `clingen` | | ClinGen gene validity and actionability |
| `diseases_db` | | Disease Ontology mappings |
| `humando` | | Human Disease Ontology (HumanDO) |
| `medgen` | | MedGen medical terminology |
| `hpo` | | Human Phenotype Ontology |
| `subcellular` | | Subcellular location mappings (SwissBioPics) |
| `hpa` | | Human Protein Atlas expression data |
| `litvar` | LARGE | LitVar2 literature variant index |
| `clinical_trials` | LARGE | ClinicalTrials.gov |
| `pdb` | | PDB structure downloads |
| `gene_list` | | Gene list rebuild |
| `citations` | | Citation database |
| `clinvar` | LARGE | ClinVar variant database |
| `uniprot` | LARGE | UniProt protein annotations |
| `aan` | | Generate Amino Acid Networks from AlphaFold |
| `vep_rest` | | Fetch VEP annotations from Ensembl REST API |

#### Source Groups

| Group | Description |
|-------|-------------|
| `all` | All data sources (default) |
| `small` | All except large downloads |
| `large` | Only large downloads |
| `annotations` | Gene annotations only |
| `essential` | Essential updates (gene_list, citations) |

**Examples:**

```bash
# Update only small sources
synaptica update small

# Update all annotations
synaptica update annotations

# Generate AAN files (Amino Acid Networks)
synaptica update aan

# Fetch VEP via Ensembl REST API
synaptica update vep_rest

# Multiple sources
synaptica update iuphar hpo subcellular
```

---

### Utility Commands

#### Check Paths

Verify that required directories and files exist:

```bash
synaptica check
```

Output example:
```
  Synaptica Root     [OK]     /mnt/internserver1_data/damien_test/Synaptica
  Gene List          [OK]     /mnt/internserver1_data/damien_test/UniProt/gene_list.csv
  VEP Directory      [OK]     /mnt/internserver1_data/damien_test/VEP
```

#### Compress Annotations

Compress all `annotations.json` files to `annotations.json.gz`:

```bash
synaptica compress
```

---

## Configuration

Configuration is in `config/development.yaml` or `config/base.yaml`:

```yaml
# Data paths
synaptica_path: /mnt/internserver1_data/damien_test/Synaptica
gene_list_path: /mnt/internserver1_data/damien_test/UniProt/gene_list.csv

# External databases
clinvar_path: /mnt/internserver1_data/damien_test/ClinVar
uniprot_path: /mnt/internserver1_data/damien_test/UniProt
iuphar_path: /mnt/internserver1_data/damien_test/IUPHAR
hpa_path: /mnt/internserver1_data/damien_test/Transcriptomics/HumanProteinAtlas
clingen_path: /mnt/internserver1_data/damien_test/ClinGen
litvar_db: /mnt/internserver1_data/damien_test/LitVar
clinical_trial_db: /mnt/internserver1_data/damien_test/ClinicalTrials

# Generated data
pdb_directory: /mnt/internserver1_data/Annotations_Data/AF2_DefaultStructures/
aan_directory: /mnt/internserver1_data/damien_test/AAN
```

---

## Output Structure

After running `synaptica variant` or `synaptica batch`:

```
{synaptica_path}/
└── {GENE}/
    └── {VARIANT}/
        └── annotations.json
```

Example:
```
/mnt/internserver1_data/damien_test/Synaptica/
└── SCN1A/
    └── SCN1A_R1924C/
        └── annotations.json
```

### Annotation JSON Contents

```json
{
  "gene": "SCN1A",
  "variant": "R1924C",
  "uniprot": {...},
  "clinvar": {...},
  "vep": {...},
  "expression": {...},
  "diseases": {...},
  "drugs": {...},
  "clingen": {...},
  "residue_metrics": {...},
  "related_variants": {...}
}
```

---

## Common Workflows

### Initial Setup

```bash
# 1. Check paths are configured
synaptica check

# 2. Update all databases
synaptica update

# 3. Generate AAN files (optional, for related variants)
synaptica update aan

# 4. Test with single variant
synaptica variant --gene-name SCN1A --original-aa R --position 1924 --substituted-aa C
```

### Production Run

```bash
# Full batch with checkpointing
synaptica batch --run-type SNV

# Resume if interrupted
synaptica batch --resume
```

### Debugging

```bash
# Test mode with 2 genes
synaptica batch --test --test-number 2

# Jump to specific gene
synaptica batch --jump-to KCNQ2

# List update sources
synaptica update --list
```

---

## Troubleshooting

### Missing Data Warnings

The pipeline will warn about missing data files:

```
WARNING │ Combined VEP output not found
WARNING │ Bosselman predictions not found
WARNING │ MissION predictions not found
```

Some data requires external generation:
- **VEP output**: Run Ensembl VEP locally or use `synaptica update vep_rest`
- **Bosselman/MissION predictions**: Internal ML models
- **AAN graphs**: Generated with `synaptica update aan`

### Slow Startup

- ClinVar is large (~8M variants). Use `--skip-large` for faster init
- VEP REST caching helps with repeated queries

### Empty Results

- Check that gene is in `gene_list.csv`
- Verify file permissions on data directories
- Run `synaptica check` to verify paths

---

## Version

```bash
synaptica --version
```
