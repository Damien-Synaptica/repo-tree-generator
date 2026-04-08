  # Synaptica ReportGeneration Pipeline -- Complete Technical Documentation

## Table of Contents

1. [Introduction](#1-introduction)
2. [Repository Structure](#2-repository-structure)
3. [Configuration System](#3-configuration-system)
4. [Data Architecture & Storage](#4-data-architecture--storage)
5. [Pipeline Entry Points](#5-pipeline-entry-points)
6. [Master Orchestrator -- synaptica.core.pipeline](#6-master-orchestrator----synapticacorepipeline)
7. [Annotation Modules (Detailed)](#7-annotation-modules-detailed)
   - 7.1 [Variant Effect Predictor (VEP)](#71-variant-effect-predictor-vep----synapticaannotationsvepservice)
   - 7.2 [UniProt Protein Annotations](#72-uniprot-protein-annotations----synapticaannotationsuniprot)
   - 7.3 [ClinVar Integration](#73-clinvar-integration----synapticaannotationsclinvar)
   - 7.4 [Related Variants Discovery](#74-related-variants-discovery----synapticaannotationsrelatedvariants)
   - 7.5 [Amino Acid Residue Distance Metrics](#75-amino-acid-residue-distance-metrics----synapticaannotationsresiduemetrics)
   - 7.6 [Functional Impact Predictions](#76-functional-impact-predictions----synapticaannotationsfunctionalpredictions)
   - 7.7 [IUPHAR Drug/Ligand Data](#77-iuphar-drugligand-data----synapticaannotationsdrugs)
   - 7.8 [Tissue & Brain Expression](#78-tissue--brain-expression----synapticaannotationsexpression)
   - 7.9 [Subcellular Localization](#79-subcellular-localization----synapticaannotationssubcellular)
   - 7.10 [Disease Associations (Jensen Lab)](#710-disease-associations-jensen-lab----synapticaannotationsdiseases)
   - 7.11 [ClinGen Gene-Disease Validity](#711-clingen-gene-disease-validity----synapticaannotationsclingen)
   - 7.12 [MedGen Nomenclature](#712-medgen-nomenclature----synapticaannotationsmedgen)
   - 7.13 [LitVar2 Literature Mining](#713-litvar2-literature-mining----synapticaannotationslitvar)
   - 7.14 [Treatment History](#714-treatment-history----synapticaannotationstreatment)
   - 7.15 [Human Phenotype Ontology](#715-human-phenotype-ontology----synapticaannotationshpo)
   - 7.16 [PDB Structure Downloads](#716-pdb-structure-downloads----synapticaannotationspdb)
   - 7.17 [Clinical Trials](#717-clinical-trials----synapticaannotationsclinicaltrials)
   - 7.18 [Europe PMC & Citations](#718-europe-pmc--citations----synapticaannotationsclinicaltrialssearch--synapticaservicescitations)
8. [VEP Handling & VCF Processing](#8-vep-handling--vcf-processing)
9. [Post-Processing & Analysis](#9-post-processing--analysis----synapticaservicesannotationservice)
10. [Database Update System](#10-database-update-system)
11. [Gene List Management](#11-gene-list-management----synapticaservicesgeneservice)
12. [Output Format & JSON Schema](#12-output-format--json-schema)
13. [Caching Architecture](#13-caching-architecture)
14. [Report Generation (Text Production)](#14-report-generation-text-production)
15. [Helper Scripts & Quality Control](#15-helper-scripts--quality-control)
16. [Archive: Research & Exploratory Scripts](#16-archive-research--exploratory-scripts)
17. [Dependencies & Requirements](#17-dependencies--requirements)
18. [Complete Data Flow Diagram](#18-complete-data-flow-diagram)

---

## 1. Introduction

**Synaptica ReportGeneration** is a comprehensive bioinformatics pipeline for generating clinically relevant genetic variant annotation reports. The system processes **single nucleotide variants (SNVs)** -- along with double and triple nucleotide variants (DNVs/TNVs) -- across a curated panel of epilepsy-related ion channel genes, and produces structured JSON annotation files that integrate data from **13+ external biological databases** and prediction tools.

The pipeline is designed to support clinical variant interpretation following the **ACMG-AMP (American College of Medical Genetics and Genomics / Association for Molecular Pathology)** standards and guidelines for classifying sequence variants.

### What the pipeline does, end-to-end

1. Takes a curated list of epilepsy-related genes (ion channels, primarily)
2. Generates **all possible missense variants** for each gene from coding sequences
3. Runs each variant through **Ensembl VEP** with multiple pathogenicity plugins
4. Annotates each variant with protein features, disease associations, structural context, drug interactions, expression data, literature references, and clinical trial connections
5. Outputs a structured `annotations.json` for every single variant, organized in a `{gene}/{gene}_{refAA}_{pos}_{altAA}/` directory hierarchy
6. Generates SVG figures for tissue expression, brain expression, and subcellular localization
7. Post-processes outputs to extract PMIDs, compute coverage statistics, and compress for storage

---

## 2. Repository Structure

```
synaptica-reportgeneration/
|
|-- src/synaptica/                  # Main package
|   |-- cli/                        # Command-line interfaces
|   |   |-- main.py                 # Main CLI entry point
|   |   |-- batch.py                # Batch processing
|   |   |-- variant.py              # Single variant annotation
|   |   |-- update.py               # Database updates
|   |   |-- manage.py                # Cache management
|   |
|   |-- core/                       # Core pipeline orchestration
|   |   |-- master.py                # Main orchestrator
|   |   |-- pipeline.py              # Pipeline context & initialization
|   |   |-- registry.py              # Module registry
|   |   |-- batch.py                 # Batch processing logic
|   |   |-- json_builder.py          # JSON output builder
|   |   |-- checkpoint.py            # Checkpoint & resume system
|   |
|   |-- domain/                     # Domain models
|   |   |-- variant.py               # Variant model
|   |   |-- gene.py                  # Gene model
|   |   |-- annotation.py             # Annotation model
|   |   |-- identifiers.py           # Identifiers (ENSG, ENST, etc.)
|   |   |-- enums.py                 # Enumerations
|   |
|   |-- annotations/                 # Annotation modules (one per data source)
|   |   |-- vep/                    # Variant Effect Predictor
|   |   |-- uniprot/                 # UniProt protein annotations
|   |   |-- clinvar/                 # ClinVar database
|   |   |-- related_variants/        # Structural/domain neighbor variants
|   |   |-- residue_metrics/         # AA substitution distance metrics
|   |   |-- functional_predictions/   # Functional impact (Bosselman/MissION/Literature)
|   |   |-- drugs/                   # IUPHAR drug-target interactions
|   |   |-- expression/              # HPA tissue & brain expression SVGs
|   |   |-- subcellular/             # SwissBioPics subcellular localization
|   |   |-- diseases/                # Jensen Lab disease associations
|   |   |-- clingen/                 # ClinGen gene-disease validity
|   |   |-- medgen/                  # MedGen nomenclature mapping
|   |   |-- litvar/                  # LitVar2 literature-variant mining
|   |   |-- treatment/               # Treatment dataset
|   |   |-- hpo/                     # Human Phenotype Ontology
|   |   |-- pdb/                     # PDB structure downloads
|   |   |-- clinical_trials/         # ClinicalTrials.gov integration
|   |
|   |-- services/                    # Business logic services
|   |   |-- gene_service.py          # Gene list management
|   |   |-- citations_service.py     # PubMed citation management
|   |   |-- variant_service.py       # Variant processing
|   |   |-- annotation_service.py   # Annotation orchestration
|   |   |-- report_service.py        # Report generation
|   |
|   |-- caching/                     # Caching infrastructure
|   |   |-- manager.py               # Cache manager
|   |   |-- memory_cache.py         # In-memory cache
|   |   |-- disk_cache.py            # Disk-based cache
|   |   |-- decorators.py           # Cache decorators
|   |
|   |-- utils/                       # Utilities
|   |   |-- config.py               # Configuration loading
|   |   |-- logging.py               # Logging setup
|   |   |-- file_io.py              # File I/O helpers
|   |   |-- validators.py           # Validation functions
|   |   |-- exceptions.py           # Custom exceptions
|   |   |-- gzip_utils.py           # Gzip compression utilities
|   |   |-- parallel.py             # Parallel processing utilities
|   |
|   |-- version.py                   # Version info
|
|-- config/                         # YAML configuration
|   |-- base.yaml                   # Base configuration
|   |-- development.yaml            # Development overrides
|   |-- production.yaml             # Production overrides
|   |-- test.yaml                   # Test configuration
|
|-- scripts/                        # Execution scripts
|   |-- run_batch.py                # Run batch processing
|   |-- run_variant.py              # Run single variant
|   |-- update_databases.py         # Update databases
|   |-- compress_outputs.py         # Compress outputs
|   |-- rebuild_indexes.py          # Rebuild search indexes
|
|-- tests/                          # Test suite
|   |-- unit/                       # Unit tests
|   |-- integration/                # Integration tests
|   |-- fixtures/                   # Test fixtures
|
|-- docker/                         # Docker deployment
|   |-- Dockerfile                  # Docker image
|   |-- docker-compose.yml          # Docker Compose
|   |-- entrypoint.sh               # Entry point script
|
|-- docs/                           # Documentation
|
|-- notebooks/                      # Jupyter notebooks
|
|-- logs/                           # Log files
|
|-- pyproject.toml                  # Package configuration
|-- requirements.txt               # Python dependencies
|-- Makefile                        # Build automation
|-- .env.example                    # Environment template
|-- README.md                       # Overview
```

---

## 3. Configuration System

The pipeline uses **environment-aware YAML configuration** with a base configuration and environment-specific overrides. The `SYNAPTICA_ENV` environment variable determines which config to load:

```python
# From synaptica.utils.config
from synaptica.utils.config import get_config

config = get_config()  # Loads base.yaml, then environment-specific overrides
```

Configuration files:
- `config/base.yaml` - Base configuration with defaults
- `config/development.yaml` - Development overrides
- `config/production.yaml` - Production overrides
- `config/test.yaml` - Test configuration

Environment is set via `.env` file or `SYNAPTICA_ENV` environment variable.

### Configuration Keys (base.yaml)

| Key | Path | Description |
|-----|------|-------------|
| `gene_list_path` | `/mnt/data/ReportDatabase/UniProt/gene_list.csv` | Master gene list with ENSG/ENST/ENSP/PDB IDs |
| `VEP_path` | `/mnt/data/ReportDatabase/VEP/` | VEP input/output directory (split into 10 shards) |
| `vep_executable` | `/home/artoghrul/ensembl-vep/vep` | Local VEP installation |
| `synaptica_path` | `/mnt/data/ReportDatabase/Synaptica/` | Main output directory for annotations |
| `uniprot_path` | `/mnt/data/ReportDatabase/UniProt/` | UniProt XML files per gene |
| `pdb_directory` | `/mnt/data/Annotations_Data/AF2_DefaultStructures/` | AlphaFold2 PDB structures |
| `aan_directory` | `/mnt/data/ReportDatabase/AAN` | Pre-computed amino acid network pickles |
| `iuphar_path` | `/mnt/data/ReportDatabase/IUPHAR/interactions.csv` | IUPHAR drug interactions |
| `hpa_path` | `/mnt/data/ReportDatabase/Transcriptomics/HumanProteinAtlas/` | Human Protein Atlas data |
| `default_subcellular_svg` | `/mnt/data/ReportDatabase/SwissBioPics/Animal_cells.svg` | SwissBioPics SVG template |
| `subcell_description_path` | `/mnt/data/ReportDatabase/UniProt/subcell.txt` | UniProt subcellular definitions |
| `residue_features_path` | `/mnt/data/ReportDatabase/ResidueLevel/ResidueLevelFeatures.tsv` | Residue-level feature annotations |
| `clinvar_path` | `/mnt/data/ReportDatabase/ClinVar/` | ClinVar XML and SQLite databases |
| `clingen_path` | `/mnt/data/ReportDatabase/ClinGen/` | ClinGen validity and actionability data |
| `medgen_path` | `/mnt/data/ReportDatabase/MedGen/` | MedGen mapping files |
| `citations_db` | `/mnt/data/ReportDatabase/PubMed/citations.db` | SQLite citations database |
| `diseases_db` | `/mnt/data/ReportDatabase/DiseasesDB` | Jensen Lab DISEASES database |
| `litvar_db` | `/mnt/data/ReportDatabase/LitVar/` | LitVar2 variant-literature index |
| `func_file_bosselman` | `.../FuncAnnotations/bosselman_mlt_predictions.parquet` | Bosselman MLT predictions |
| `func_file_mission` | `.../FuncAnnotations/3B_BF_GO_inference_predictions.csv` | MissION GOF predictions |
| `func_file_literature` | `.../FuncAnnotations/FunctionalStudies_Synaptica.tsv` | Literature functional studies |
| `clinical_trial_db` | `/mnt/data/ReportDatabase/ClinicalTrials/` | ClinicalTrials.gov JSON |
| `disease_ontology_file` | `.../DiseasesDB/HumanDO.obo` | Human Disease Ontology OBO |
| `treatment_dataset` | `.../Synaptica/Treatment/SynapticaTreatmentDataset.csv` | Treatment history dataset |
| `hpo_path` | `/mnt/data/ReportDatabase/HPO/` | Human Phenotype Ontology files |

Environment-specific files (development.yaml, production.yaml) override these defaults.

---

## 4. Data Architecture & Storage

All biological databases are stored locally on a shared NFS mount under `/mnt/data/ReportDatabase/` with this hierarchy:

```
ReportDatabase/
|-- UniProt/
|   |-- gene_list.csv              # Master gene list (gene, ENSG, ENST, ENSP, PDB)
|   |-- {GENE_NAME}.xml            # Downloaded UniProt XML per gene
|   |-- subcell.txt                # UniProt subcellular location definitions
|
|-- VEP/
|   |-- split1/ ... split10/       # VEP processing shards
|   |   |-- combined_variants_output_*.txt  # VEP output files
|   |   |-- *.vcf                  # VCF input files
|   |-- combined_vep_output_across_splits.csv  # Merged VEP results
|
|-- Synaptica/
|   |-- All_SNVs_All_Genes.csv     # All generated SNVs across all genes
|   |-- {GENE_NAME}/               # Per-gene output directory
|   |   |-- {GENE}_{AA}_{POS}_{AA}/
|   |   |   |-- annotations.json   # Final annotation output
|   |   |   |-- annotations.json.gz # Compressed annotation
|   |   |   |-- figures/           # SVG visualizations
|   |-- Treatment/
|       |-- SynapticaTreatmentDataset.csv
|
|-- AAN/
|   |-- {GENE_NAME}_AAN.pickle     # Pre-computed amino acid network graphs
|
|-- ClinVar/
|   |-- ClinVarVariationRelease_*.xml.gz  # Raw ClinVar XML
|   |-- ClinVarVariationRelease.xml.gz    # Active ClinVar file
|   |-- Synaptica.db               # Filtered SQLite (Variants + ClinVarAccessions)
|
|-- ClinGen/
|   |-- gene-disease-validity.csv  # Gene-disease validity classifications
|   |-- adult-actionability.json   # Adult clinical actionability
|   |-- pediatric-actionability.json # Pediatric actionability
|
|-- DiseasesDB/
|   |-- {gene}_knowledge.tsv       # Knowledge-based disease associations
|   |-- {gene}_textmining.tsv      # Text-mined disease associations
|   |-- HumanDO.obo                # Disease Ontology hierarchy
|
|-- IUPHAR/
|   |-- interactions.csv           # Drug-target interaction database
|
|-- LitVar/
|   |-- litvar2_variant.jsonl      # Raw LitVar2 data (NCBI FTP)
|   |-- litvar2_gene_index.json    # Pre-computed gene->byte offset index
|
|-- Transcriptomics/HumanProteinAtlas/
|   |-- rna_tissue_consensus.tsv   # Tissue expression (nTPM)
|   |-- normal_tissue.tsv          # Normal tissue protein levels
|   |-- rna_single_cell_type.tsv   # Single-cell type expression
|   |-- rna_brain_fantom.tsv       # Brain FANTOM expression
|   |-- rna_brain_hpa.tsv          # Brain HPA expression
|   |-- rna_brain_gtex.tsv         # Brain GTEx expression
|   |-- brain_single_nuclei_cluster.tsv  # Siletti brain single-nuclei
|
|-- MedGen/
|   |-- MedGen_HPO_OMIM_Mapping.txt
|   |-- mim2gene_medgen
|   |-- Names.RRF
|
|-- PubMed/
|   |-- citations.db               # SQLite with citation details
|
|-- FuncAnnotations/
|   |-- bosselman_mlt_predictions.parquet
|   |-- 3B_BF_GO_inference_predictions.csv
|   |-- FunctionalStudies_Synaptica.tsv
|
|-- SwissBioPics/
|   |-- Animal_cells.svg           # Base SVG template
|
|-- HPO/
|   |-- hp.obo / hp.csv            # Human Phenotype Ontology
|
|-- ClinicalTrials/
|   |-- ctg-studies.json           # Full ClinicalTrials.gov dataset
|   |-- gene_results/              # Per-gene clinical trial matches
|
|-- Annotations_Data/AF2_DefaultStructures/
|   |-- {pdb_id}.pdb               # AlphaFold2 protein structures
```

---

## 5. Pipeline Entry Points

The pipeline provides multiple CLI entry points via the `synaptica` package:

### 5.1 `synaptica batch` -- Full Batch Processing

Processes all possible missense variants across all genes in the gene list.

```bash
synaptica batch [options]
# or
python -m synaptica.cli.batch [options]
```

| Flag | Description |
|------|-------------|
| `--run-type SNV` | Variant type to process (SNV, DNV, TNV) |
| `--test` | Enable test mode (limits variants) |
| `--test-number N` | Number of test variants (default: 10) |
| `--jump-to GENE` | Skip to a specific gene |
| `--resume` | Resume from checkpoint file |

### 5.2 `synaptica variant` -- Single Variant Testing

Annotates a single variant for debugging/verification.

```bash
synaptica variant \
    --gene-name SCN1A \
    --original-aa R \
    --position 582 \
    --substituted-aa C
```

### 5.3 `synaptica update` -- Database Updates

Updates one or more external databases.

```bash
synaptica update [data_sources...]
synaptica update --skip-large
synaptica update --list
```

Available data sources: `iuphar`, `clingen`, `diseases_db`, `humando`, `medgen`, `hpo`, `subcellular`, `hpa`, `litvar`, `clinical_trials`, `pdb`, `gene_list`, `citations`, `uniprot`, `clinvar`.

### 5.4 Other Commands

```bash
synaptica check              # Verify local data paths
synaptica compress           # Compress annotation outputs to gzip
synaptica-manage             # Cache management
```

---

## 6. Master Orchestrator -- `synaptica.core.master` / `synaptica.core.pipeline`

This is the central coordination module. The `PipelineContext` class imports all annotation modules, initializes their caches, and processes variants.

### 6.1 Initialization Phase

At initialization, the pipeline triggers **global cache initialization** in every annotation module via the module registry. This front-loads expensive I/O operations so that per-variant lookups are O(1) dictionary hits:

```
Annotation modules initialized at startup (via PipelineContext._register_modules()):
- VEPService              -> loads combined VEP output, builds variant lookup dict
- UniProtService          -> parses UniProt XMLs, caches gene_info/features/disease
- ClinVarService          -> loads ClinVar data, caches all variants per gene
- RelatedVariantsService  -> loads AAN pickles, ClinVar data, domain regions
- DrugsService            -> loads IUPHAR interactions.csv into hash table
- ExpressionService      -> loads HPA tissue/brain/single-nuclei data
- SubcellularService      -> parses SwissBioPics subcell definitions
- DiseasesService         -> loads per-gene disease TSVs + Disease Ontology
- ClinGenService          -> downloads/parses gene-disease validity + actionability
- FunctionalPredictionsService -> loads Bosselman parquet, Mission CSV, Literature TSV
- LitVarService          -> builds gene->byte offset index from NCBI FTP data
- TreatmentService       -> loads treatment dataset CSV
- MedGenService          -> loads MedGen mapping files
- HPOService              -> loads HPO hierarchy
- PDBService             -> manages AlphaFold2 structure downloads
- ClinicalTrialsService  -> manages ClinicalTrials.gov data
```

### 6.2 batch_master() Flow

```
batch_master()
|
|-- Read gene_list.csv
|-- For each gene:
|   |-- Read All_SNVs_All_Genes.csv, filter to current gene
|   |-- For each variant (original_aa, position, substituted_aa):
|   |   |-- Check if annotations.json already exists (skip if so)
|   |   |-- Call master(gene, original_aa, position, substituted_aa)
|   |   |   |-- (see section 6.3 below)
|   |   |-- Save annotations.json
|   |   |-- Save checkpoint progress
|   |
|-- Log completion statistics
```

### 6.3 master() -- The Core Annotation Function

The `master()` function calls every annotation module and assembles the final JSON:

```python
def master(gene_name, original_aa, position, substituted_aa, ...):
    result = {}

    # 1. VEP annotations (consequence, pathogenicity scores, gnomAD AF, rsID)
    result['vep'] = get_vep_annotations(gene_name, original_aa, position, substituted_aa)

    # 2. UniProt gene information (name, function, identifiers)
    result['gene_info'] = get_gene_info(gene_name)

    # 3. UniProt protein features at this position (domains, binding sites, etc.)
    result['features'] = get_features_at_position(gene_name, position)

    # 4. UniProt disease associations (OMIM, Orphanet)
    result['disease'] = get_disease_info(gene_name)

    # 5. Amino acid substitution distance metrics
    result['residue'] = get_residue_distance(original_aa, substituted_aa)

    # 6. Functional impact predictions (Bosselman, Mission, Literature)
    result['functional'] = get_functional_annotations(gene_name, original_aa, position, substituted_aa)

    # 7. Related variants (structural neighbors + domain co-location + ClinVar)
    result['related_variants'] = get_related_variants(gene_name, position, ...)

    # 8. IUPHAR drug interactions
    result['drugs'] = get_iuphar_drugs(gene_name)

    # 9. Tissue expression (also generates SVG figures)
    result['expression'] = get_expression_data(gene_name)

    # 10. Brain expression (also generates SVG figures)
    result['brain_expression'] = get_brain_expression(gene_name)

    # 11. Subcellular localization (also generates SVG)
    result['subcellular'] = get_subcellular_location(gene_name)

    # 12. Jensen Lab disease associations
    result['diseases_db'] = get_diseases_db(gene_name)

    # 13. ClinGen gene-disease validity
    result['clingen'] = get_clingen_data(gene_name)

    # 14. ClinVar data for this variant
    result['clinvar'] = get_clinvar_data(gene_name, position, ...)

    # 15. LitVar2 literature references
    result['litvar'] = get_litvar_data(gene_name, original_aa, position, substituted_aa)

    # 16. Treatment history
    result['treatment'] = get_treatment_data(gene_name, original_aa, position, substituted_aa)

    # 17. MedGen name resolution for disease IDs
    # (Called as needed to resolve OMIM/MedGen IDs found in other modules)

    return result
```

### 6.4 Checkpoint & Resume System

The `batch_master()` function saves progress to a JSON checkpoint file after each gene is completed:

```json
{
    "last_completed_gene": "SCN1A",
    "last_completed_variant_index": 4521,
    "timestamp": "2025-04-15T10:32:00"
}
```

When `--resume` is passed, processing resumes from the last checkpoint. The `--jump_to GENE` flag allows manually skipping to a specific gene.

### 6.5 process_related_variants()

A separate function that handles post-processing of related variants, enriching them with additional ClinVar accession data and formatting for the final output.

### 6.6 rationalize_json()

A cleanup function that scans all generated annotation files and performs consistency checks, fixing any structural issues in the JSON output.

---

## 7. Annotation Modules (Detailed)

Each module follows a consistent pattern:
1. **Module-level config loading** via `synaptica.utils.config.get_config()`
2. **Global cache initialization** at import time (data loaded into module-level dictionaries)
3. **Public lookup functions** that take gene/variant parameters and return dictionaries
4. **Update/download functions** for refreshing the underlying data

---

### 7.1 Variant Effect Predictor (VEP) -- `synaptica.annotations.vep.service`

**Purpose**: Generates all possible missense variants and retrieves VEP consequence annotations including pathogenicity predictions.

**Key Functions**:

| Function | Description |
|----------|-------------|
| `generate_all_possible_missense_variants()` | For every gene in the gene list, generates all possible single nucleotide variants (SNVs) that cause amino acid changes. Also generates DNVs and TNVs. Uses the Ensembl coding sequence and the standard genetic code. |
| `get_vep_annotations(gene, ref_aa, pos, alt_aa)` | Looks up pre-computed VEP results for a specific variant from the cached combined output. |
| `generate_vep_input_files()` | Creates VCF-format input files for the VEP web interface, split across 10 shards for parallel processing. |
| `process_vep_output()` | Parses raw VEP output files (VCF format) and extracts relevant fields. |

**VEP Plugins Used**:
- **AlphaMissense**: DeepMind AI-based pathogenicity predictor (0-1 scale)
- **CADD**: Combined Annotation Dependent Depletion (Phred-scaled 1-99)
- **REVEL**: Rare Exome Variant Ensemble Learner meta-predictor (0-1)
- **SIFT**: Sorting Tolerant From Intolerant (0-1, <= 0.05 = damaging)
- **PolyPhen-2**: Polymorphism Phenotyping (0-1, > 0.85 = probably damaging)
- **MutationAssessor**: Evolutionary conservation-based (0-1)

**Data Extracted per Variant**:
- Consequence type (missense_variant, synonymous, etc.)
- HGVS coding and protein notation
- Exon/intron location
- rsID (dbSNP identifier)
- gnomAD allele frequency (v4 exomes)
- All pathogenicity scores above
- Associated phenotypes
- MANE Select transcript match

**Variant Generation Logic**:
The system generates all possible SNVs by iterating over each codon in the coding sequence, systematically mutating each nucleotide position (1st, 2nd, 3rd) to the three alternative bases, translating the mutant codon, and keeping only those that produce a different amino acid (missense). For DNVs, two positions within a codon are mutated simultaneously; for TNVs, all three.

**Processing Architecture**:
VEP processing is split into 10 shards (`split1` through `split10`) for parallel web-based submission to the Ensembl VEP service. Results are combined into `combined_vep_output_across_splits.csv` which is loaded at startup into an in-memory dictionary keyed by `#Uploaded_variation`.

---

### 7.2 UniProt Protein Annotations -- `synaptica.annotations.uniprot.service`

**Purpose**: Parses downloaded UniProt XML files to extract comprehensive protein information including gene details, protein features, disease associations, and structural data.

**Key Functions**:

| Function | Description |
|----------|-------------|
| `get_gene_info(gene)` | Returns gene name, function description, Ensembl IDs, UniProt accession, MANE transcript |
| `get_features_at_position(gene, pos)` | Returns all protein features overlapping a given residue position |
| `get_disease_info(gene)` | Returns OMIM and Orphanet disease associations with descriptions |
| `get_uniprot_annotations(gene)` | Returns full annotation set including synonyms, for use by other modules |
| `get_pdb_ids(gene)` | Returns list of PDB structure identifiers |
| `get_sequence(gene)` | Returns the canonical protein sequence |

**Three-Level Cache Architecture**:
```
Module startup:
  For each gene in gene_list.csv:
    Parse {gene}.xml from UniProt directory
    -> gene_info_cache[gene]     = {name, function, identifiers, ...}
    -> features_cache[gene]      = [{type, description, position, ...}, ...]
    -> disease_cache[gene]       = [{name, MIM, ORPHA, description, ...}, ...]
```

**Features Extracted**:
- Protein domains and regions (with start/end positions)
- Transmembrane segments
- Signal peptides
- Binding sites and active sites
- Modified residues (phosphorylation, glycosylation)
- Mutagenesis annotations
- Natural variants with disease associations
- Disulfide bonds
- Protein sequence length

**Disease Mapping**:
Disease entries include cross-references to OMIM (MIM numbers) and Orphanet (ORPHA numbers), which are later resolved to human-readable names using the MedGen module.

---

### 7.3 ClinVar Integration -- `synaptica.annotations.clinvar.service`

**Purpose**: Downloads the full ClinVar XML release from NCBI, filters it to only Synaptica-relevant genes, builds a local SQLite database, and provides variant lookup functions.

**Key Functions**:

| Function | Description |
|----------|-------------|
| `download_clinvar_xml()` | Downloads `ClinVarVariationRelease_*.xml.gz` from NCBI FTP |
| `build_database()` | Parses the full XML and populates `Synaptica.db` |
| `query_variants_by_gene_and_positions(gene, positions)` | Returns all ClinVar variants at specified positions |
| `get_all_variants_for_gene(gene)` | Returns all variants for a gene (used by related_variants) |

**Database Schema** (`Synaptica.db`):

```sql
-- Table: Variants
CREATE TABLE Variants (
    variation_id TEXT,
    gene TEXT,
    name TEXT,
    protein_change TEXT,
    position INTEGER,
    ref_aa TEXT,
    alt_aa TEXT,
    clinical_significance TEXT,
    review_status TEXT,
    last_evaluated TEXT,
    variation_type TEXT
);

-- Table: ClinVarAccessions
CREATE TABLE ClinVarAccessions (
    variation_id TEXT,
    accession TEXT,          -- SCV accession number
    clinical_significance TEXT,
    review_status TEXT,
    submitter TEXT,
    submission_date TEXT
);
```

**Filtering Logic**:
During database construction, only variants matching genes in the Synaptica gene list are indexed. This dramatically reduces the database size from the full ClinVar release (~millions of variants) to only the relevant subset (~tens of thousands).

**Clinical Significance Values**:
Pathogenic, Likely pathogenic, Uncertain significance, Likely benign, Benign, Conflicting classifications, Not provided, Risk factor, Drug response, etc.

---

### 7.4 Related Variants Discovery -- `synaptica.annotations.related_variants.service`

**Purpose**: For a given variant position, discovers other ClinVar-reported variants that are either structurally proximate (in 3D protein space) or located within the same protein domain. This supports ACMG-AMP criteria PM5 (different missense at same position) and PP2 (missense-constrained region).

**Three Discovery Methods**:

1. **Structural Neighbors (Amino Acid Network)**:
   - Uses pre-computed **amino acid networks (AANs)** generated from AlphaFold2 structures via the `biographs` library
   - AAN pickle files (`{gene}_AAN.pickle`) contain graph representations where nodes are residues and edges represent spatial proximity (typically < 5 angstroms between C-alpha atoms)
   - Given a query position, finds all structurally adjacent residues, then looks up ClinVar variants at those positions

2. **Domain Co-location**:
   - Identifies which UniProt domain/region the query position falls within
   - Retrieves all ClinVar variants within the same domain
   - Useful for identifying variants in functionally related regions (e.g., same selectivity filter, same voltage-sensing domain)

3. **Direct ClinVar Position Match**:
   - Returns all ClinVar variants at the exact same amino acid position (different amino acid substitutions)
   - Directly supports PM5 criterion

**Cache Architecture**:
```python
# At startup, ALL ClinVar variants are pre-loaded per gene:
all_variants_cache = {
    "SCN1A": {
        42:  [variant1, variant2, ...],   # grouped by position
        100: [variant3, ...],
        ...
    },
    "KCNQ2": { ... },
    ...
}
```

This grouping-by-position enables O(1) lookup when checking structural neighbors.

**Output Format**:
Each related variant includes: gene, position, ref_aa, alt_aa, clinical_significance, review_status, ClinVar accessions, distance from query position, discovery method (structural/domain/position).

---

### 7.5 Amino Acid Residue Distance Metrics -- `synaptica.annotations.residue_metrics.service`

**Purpose**: Computes physicochemical distance metrics between the reference and substituted amino acids, quantifying how "dramatic" the amino acid change is.

**Metrics Computed**:

| Metric | Library | Scale | Interpretation |
|--------|---------|-------|----------------|
| **BLOSUM62** | `pard` | -4 to +11 | Evolutionary substitution frequency. Negative = rare/disruptive. |
| **Grantham** | `pard` | 5-215 | Physicochemical distance (composition, polarity, volume). Higher = more different. |
| **Miyata** | `pard` | 0.06-5.13 | Factor analysis of volume and polarity. Higher = more different. |
| **Sneath** | `pard` | 5-45 | Chemical property distance. Higher = more different. |

**Usage**: `get_residue_distance("R", "C")` returns a dictionary with all four scores. Uses the `pard` (Protein Analysis of Residue Distances) library.

---

### 7.6 Functional Impact Predictions -- `synaptica.annotations.functional_predictions.service`

**Purpose**: Provides gain-of-function (GOF) and loss-of-function (LOF) predictions from three independent sources. Supports ACMG-AMP criteria PS3/BS3 when validated functional data is available.

**Three Data Sources**:

#### Bosselman Multi-Task Learning (MLT)
- **File**: `bosselman_mlt_predictions.parquet`
- **Format**: Parquet with columns for gene, position, ref_aa, alt_aa, LOF probability, GOF probability
- **Method**: Multi-task neural network trained on electrophysiological data and clinical outcomes
- **Loaded at startup** into a dictionary keyed by `(gene, position, ref_aa, alt_aa)`

#### MissION (Synaptica's Own Model)
- **File**: `3B_BF_GO_inference_predictions.csv`
- **Format**: CSV with gene, amino acid change, GOF probability
- **Interpretation**: Values < 0.5 indicate LOF; values > 0.5 indicate GOF
- **Loaded at startup** into a dictionary keyed by `(gene, aa_change)`

#### Literature-Based Functional Studies
- **File**: `FunctionalStudies_Synaptica.tsv`
- **Format**: TSV with gene, position, ref_aa, alt_aa, net functional change (LOF/GOF/neutral), supporting PMIDs
- **Source**: Manually curated from published electrophysiology and functional studies
- **Loaded at startup** into a dictionary keyed by `(gene, position, ref_aa, alt_aa)`

**Batch Functions**: Both `get_batch_functional_annotations(gene, variants_list)` and single-variant lookups are supported.

---

### 7.7 IUPHAR Drug/Ligand Data -- `synaptica.annotations.drugs.service`

**Purpose**: Returns approved drugs and pharmacological ligands that interact with the protein encoded by a given gene, sourced from the IUPHAR/BPS Guide to Pharmacology database.

**Data Source**: `interactions.csv` from the Guide to Pharmacology download page.

**Key Function**: `get_iuphar_drugs(gene_name)` returns a list of drug interactions filtered to:
- Human species only
- Target matches the gene name (checks gene column and target column)

**Fields Returned per Drug**:
- Ligand name, type, and approval status
- Action type (agonist, antagonist, inhibitor, etc.)
- Affinity values (pKi, pIC50, pKd, pEC50) with value type indicators
- Endogenous ligand flag
- Primary target flag
- Selectivity comments

**Cache**: The entire `interactions.csv` is loaded into a pandas DataFrame at startup, then filtered per gene on demand.

**Update**: `update_iuphar()` downloads the latest `interactions.csv` from the IUPHAR website.

---

### 7.8 Tissue & Brain Expression -- `synaptica.annotations.expression.service`

**Purpose**: Generates SVG visualizations of gene expression across human tissues and brain regions using data from the Human Protein Atlas (HPA).

**Two Main Outputs**:

#### Tissue Expression SVG
- Uses `rna_tissue_consensus.tsv` (RNA consensus nTPM values across tissues)
- Renders male and female body outlines with organs colored by expression level
- Color scale: white (no expression) through yellow/orange/red (high expression)
- Includes a color bar legend with nTPM values

#### Brain Expression SVG
- Uses `brain_single_nuclei_cluster.tsv` (Siletti et al. 2023 single-nuclei RNA-seq)
- Generates two complementary visualizations:
  1. **Bar plot**: Expression levels across major brain regions
  2. **Dot matrix**: Cell type-specific expression where dot size = fraction of expressing cells and dot color = mean expression level
- Cell types span neuronal subtypes (excitatory, inhibitory, modulatory) and glial cells

**Additional HPA Data Loaded**:
- `normal_tissue.tsv` - Protein-level expression (IHC)
- `rna_single_cell_type.tsv` - Single-cell type RNA expression
- `rna_brain_fantom.tsv`, `rna_brain_hpa.tsv`, `rna_brain_gtex.tsv` - Brain RNA from multiple sources

**Key Functions**:
- `get_expression_data(gene)` - Returns tissue expression dict + generates SVG
- `get_brain_expression(gene)` - Returns brain expression dict + generates SVG
- `create_tissue_svg(gene, data, output_path)` - Pure SVG generation
- `create_brain_svg(gene, data, output_path)` - Pure SVG generation

---

### 7.9 Subcellular Localization -- `synaptica.annotations.subcellular.service`

**Purpose**: Highlights the subcellular compartments where a gene's protein product is located, using the SwissBioPics Animal Cell SVG template.

**How It Works**:
1. Reads UniProt annotations for the gene to get subcellular location terms (e.g., "Cell membrane", "Cytoplasm", "Nucleus")
2. Maps these terms to SwissBioPics compartment IDs using `subcell.txt` (UniProt's controlled vocabulary of subcellular locations)
3. Modifies the base `Animal_cells.svg` to highlight the relevant compartments
4. Saves the modified SVG to the variant's figures directory

**Key Function**: `get_subcellular_location(gene)` returns location terms and generates SVG.

**Term Mapping**: The `subcell.txt` file maps human-readable terms like "Endoplasmic reticulum membrane" to SwissBioPics element IDs in the SVG.

---

### 7.10 Disease Associations (Jensen Lab) -- `synaptica.annotations.diseases.service`

**Purpose**: Provides gene-disease associations from the Jensen Lab DISEASES database, which combines text-mining of biomedical literature with curated knowledge bases.

**Two Data Types**:

| Type | File | Description |
|------|------|-------------|
| Text-mining | `{gene}_textmining.tsv` | Statistical co-occurrence of gene and disease terms in PubMed abstracts. Z-score indicates significance. |
| Knowledge | `{gene}_knowledge.tsv` | Curated associations from databases like UniProt, DisGeNET, etc. Confidence score 0-5. |

**Disease Ontology Filtering**:
A critical feature is the **minimum depth filter** using the Human Disease Ontology (`HumanDO.obo`). The Disease Ontology is a hierarchical tree; terms near the root (depth 0-1) are extremely broad (e.g., "disease", "disease of cellular proliferation"). The filter enforces `min_depth >= 2` to exclude these uninformative broad terms and only return specific, clinically meaningful disease associations.

**Key Functions**:
- `get_diseases_db(gene)` - Returns filtered text-mining and knowledge associations
- `get_disease_depth(doid)` - Computes depth of a Disease Ontology term in the hierarchy
- `update_diseases_db()` - Downloads latest files from Jensen Lab API for each gene

---

### 7.11 ClinGen Gene-Disease Validity -- `synaptica.annotations.clingen.service`

**Purpose**: Retrieves ClinGen (Clinical Genome Resource) expert-curated gene-disease validity classifications and clinical actionability assessments.

**Three Data Sources**:

1. **Gene-Disease Validity** (`gene-disease-validity.csv`):
   - Downloaded from ClinGen's curated CSV
   - Classifications: Definitive, Strong, Moderate, Limited, Disputed, Refuted, No Known Disease Relationship
   - Includes mode of inheritance

2. **Adult Actionability** (`adult-actionability.json`):
   - JSON from ClinGen API
   - Contains clinical actionability scores for adult contexts

3. **Pediatric Actionability** (`pediatric-actionability.json`):
   - JSON from ClinGen API
   - Contains clinical actionability scores for pediatric contexts

**Key Function**: `get_clingen_data(gene)` returns merged validity + actionability data.

**Update**: `update_clingen()` re-downloads all three files from ClinGen servers.

---

### 7.12 MedGen Nomenclature -- `synaptica.annotations.medgen.service`

**Purpose**: Resolves medical genetics identifiers (MIM numbers, MedGen IDs, HPO terms) to human-readable disease and phenotype names.

**Data Files** (from NCBI FTP):
- `MedGen_HPO_OMIM_Mapping.txt` - Maps HPO terms to OMIM disease identifiers
- `mim2gene_medgen` - Maps MIM numbers to gene and MedGen CUI identifiers
- `Names.RRF` - Maps MedGen CUI identifiers to preferred concept names

**Key Functions**:
- `get_mim_name(mim_number)` - Resolves a MIM number to its disease name
- `get_medgen_name(medgen_id)` - Resolves a MedGen CUI to its concept name
- `update_medgen()` - Downloads latest files from NCBI FTP

**Usage Pattern**: Called by other modules (UniProt, ClinVar) whenever they encounter raw MIM/MedGen identifiers that need human-readable names for the report.

---

### 7.13 LitVar2 Literature Mining -- `synaptica.annotations.litvar.service`

**Purpose**: Finds PubMed publications that specifically mention a given genetic variant, using NCBI's LitVar2 database.

**Data Source**: `litvar2_variant.jsonl` downloaded from NCBI FTP (`ftp.ncbi.nlm.nih.gov`). This is a large JSONL file where each line is a JSON object mapping a variant to its associated PubMed IDs.

**Indexing Strategy**:
Because the JSONL file is very large (multi-GB), a **byte-offset index** is built at startup:
1. Run `grep -b` on the file to find byte offsets for each gene name
2. Store as `litvar2_gene_index.json`: `{gene: [byte_offset1, byte_offset2, ...]}`
3. For lookups, seek directly to the byte offset and read only the relevant line
4. This provides fast O(1) access without loading the entire file into memory

**Key Function**: `get_litvar_data(gene, ref_aa, position, alt_aa)` returns a list of PubMed IDs that reference this specific variant.

**Update**: `update_litvar()` re-downloads from NCBI FTP and rebuilds the index.

---

### 7.14 Treatment History -- `synaptica.annotations.treatment.service`

**Purpose**: Returns published treatment information for patients carrying the same or closely related variant, from Synaptica's curated treatment dataset.

**Data Source**: `SynapticaTreatmentDataset.csv` -- a manually curated CSV containing variant-level treatment data extracted from published case reports and clinical studies.

**Fields**:
- Gene, position, ref_aa, alt_aa (variant identifier)
- Treatment/drug name
- Effectiveness (effective/ineffective/partial)
- Clinical outcome
- Source PMID

**Filtering**: Only missense variants are included. The dataset is filtered at startup to remove non-missense entries.

**Key Function**: `get_treatment_data(gene, ref_aa, position, alt_aa)` returns treatment history for the exact variant match.

---

### 7.15 Human Phenotype Ontology -- `synaptica.annotations.hpo.service`

**Purpose**: Downloads and parses the Human Phenotype Ontology (HPO) `hp.obo` file, extracting term IDs and names into a searchable CSV.

**Process**:
1. Downloads `hp.obo` from the HPO website
2. Parses OBO format (each `[Term]` stanza)
3. Extracts `id` (HP:XXXXXXX) and `name` fields
4. Saves to `hp.csv` for fast lookup

**Key Function**: `update_hpo()` performs the download and parse. HPO terms are referenced by other modules (MedGen, ClinVar) for phenotype descriptions.

---

### 7.16 PDB Structure Downloads -- `synaptica.annotations.pdb.service`

**Purpose**: Downloads protein structure files from the Protein Data Bank for all genes in the gene list.

**Implementation**:
- Uses BioPython's `Bio.PDB.PDBList` module
- Downloads in PDB format to the configured PDB directory
- Supports parallel downloads using Python's `concurrent.futures`
- PDB IDs are sourced from the UniProt XML cross-references

**Key Function**: `download_all_pdb_structures()` iterates over the gene list, extracts PDB IDs from UniProt data, and downloads all structures.

---

### 7.17 Clinical Trials -- `synaptica.annotations.clinical_trials.service`

**Purpose**: Searches ClinicalTrials.gov data for trials related to each gene in the gene list.

**Data Acquisition**:
- Uses **Selenium WebDriver** to automate downloading the full ClinicalTrials.gov dataset as JSON from `https://clinicaltrials.gov/search`
- The download process opens Chrome, navigates to the search page, selects JSON format, and initiates the download
- Resulting file: `ctg-studies.json` (multi-GB, one JSON object per line)

**Search Strategy** (`fast_json_search()`):
- Uses OS-level `grep` for fast text searching through the massive JSON file
- For each gene, constructs an OR pattern combining the gene name and all its UniProt synonyms: `gene|synonym1|synonym2`
- Grep finds matching line numbers, then `sed` extracts complete JSON objects at those lines
- Results are saved as `gene_results/{gene}_results.json`

**Key Functions**:
- `update_clinical_trials()` - Downloads fresh data via Selenium, triggers gene search
- `search_all_genes(force=False)` - Searches for all genes; skips existing results unless `force=True`
- `fast_json_search(term)` - Low-level search on the JSON file

---

### 7.18 Europe PMC & Citations -- `synaptica.annotations.clinical_trials.search` & `synaptica.services.citations_service`

**Purpose**: Manages literature citations -- fetching publication details from PubMed, retrieving full-text articles from Europe PMC, and maintaining a local citations database.

#### synaptica.services.citations_service -- PubMed Citation Database

**Database**: `citations.db` (SQLite) with a `citations` table containing:
- `pubmed_id` - PubMed identifier
- `title`, `authors`, `journal`, `year`, `volume`, `pages`
- `abstract`
- `doi`
- Publication type (journal article vs. book chapter)

**Key Functions**:
- `fetch_citation_details(pmids)` - Fetches citation metadata from PubMed Entrez API in batches (max 200 per request)
- `get_citation(pmid)` - Returns cached citation or fetches from API
- `update_citations()` - Batch-updates all citations referenced in annotation outputs
- `quality_control()` - Deduplication and consistency checks on the database

**API**: Uses NCBI Entrez E-Utilities (`efetch`) with XML response parsing. Handles both `<PubmedArticle>` and `<PubmedBookArticle>` formats.

#### synaptica.annotations.clinical_trials.search -- Full-Text & Citation Counts

**Functions**:
- `save_pmc_fulltext_as_html(pmc_id)` - Downloads full-text XML from Europe PMC and converts to formatted HTML, preserving headings, paragraphs, and text formatting
- `add_pmc_ids_to_database()` - Uses the PMC ID Converter API to map PubMed IDs to PMC IDs and stores them in the citations database
- `fetch_and_store_citations(citations_db)` - Fetches citation counts and citing article IDs from the Europe PMC Citations API
- `get_all_pmc_ids()` - Retrieves all PMC IDs from the database

**PMC ID Conversion**: Uses the NCBI PMC ID Converter API (`https://www.ncbi.nlm.nih.gov/pmc/utils/idconv/v1.0/`) to translate PubMed IDs to PMC IDs, enabling full-text access.

---

## 8. VEP Handling & VCF Processing

### vep_handling.py

**Purpose**: Processes raw VEP output files (VCF format with VEP annotations in the INFO field) and matches input variants to their VEP results.

**Key Function**: `vep_matcher(input_variants, vep_output_file)`

**Matching Logic**:
1. Parses the VEP VCF output, extracting the CSQ (consequence) INFO field
2. For each input variant, finds the matching VEP output line using:
   - Chromosome, position, reference allele, alternative allele
   - **MANE_Select transcript filter**: Only considers VEP annotations on the MANE Select transcript to ensure canonical results
3. Extracts all relevant fields from the CSQ string (pipe-delimited within VCF)

**VCF Format Handling**: Handles standard VCF v4.x format including multi-allelic sites, complex indels, and VEP-specific CSQ format strings.

---

## 9. Post-Processing & Analysis -- `synaptica.services.annotation_service`

**Purpose**: Performs post-processing on generated annotation files including PMID extraction, coverage analysis, and compression.

**Key Functions**:

| Function | Description |
|----------|-------------|
| `extract_all_pmids()` | Scans all annotations.json files and extracts every PubMed ID referenced anywhere in the annotations. Creates a master list for citation fetching. |
| `analyse_disease_coverage()` | Computes statistics on disease association coverage across all variants (% with OMIM, Orphanet, ClinGen data, etc.) |
| `create_litvar_lookup()` | Builds an inverted index from the LitVar data for fast PMID-to-variant lookups |
| `evaluate_functional_impact()` | Analyzes the distribution of LOF/GOF predictions across all variants |
| `compress_annotations()` | Compresses all `annotations.json` files to `annotations.json.gz` using gzip, significantly reducing storage requirements |
| `get_annotation_statistics()` | Generates summary statistics (total variants processed, annotation completeness rates, etc.) |

**Compression**: After batch processing completes, `compress_annotations()` walks the entire output directory tree and gzips every `annotations.json`, typically achieving 80-90% size reduction.

---

## 10. Database Update System

The update system is accessible via `synaptica update` and orchestrated by `PipelineContext._register_updaters()`.

### Update Functions by Module

| Module | Update Function | Source | Method |
|--------|----------------|--------|--------|
| `synaptica.annotations.drugs` | `update_iuphar()` | Guide to Pharmacology | HTTP download of `interactions.csv` |
| `synaptica.annotations.clingen` | `update_clingen()` | ClinGen | HTTP download of CSV + JSON API |
| `synaptica.annotations.diseases` | `update_diseases_db()` | Jensen Lab | HTTP API per gene |
| `synaptica.annotations.diseases` | `update_humando()` | Disease Ontology | HTTP download of `HumanDO.obo` |
| `synaptica.annotations.medgen` | `update_medgen()` | NCBI FTP | FTP download of mapping files |
| `synaptica.annotations.hpo` | `update_hpo()` | HPO | HTTP download of `hp.obo` |
| `synaptica.annotations.subcellular` | `update_subcellular()` | UniProt | HTTP download of `subcell.txt` |
| `synaptica.annotations.expression` | `update_hpa()` | HPA | HTTP download of multiple TSV files |
| `synaptica.annotations.litvar` | `update_litvar()` | NCBI FTP | FTP download + index rebuild |
| `synaptica.annotations.clinical_trials` | `update_clinical_trials()` | ClinicalTrials.gov | Selenium automated download |
| `synaptica.annotations.pdb` | `download_all_pdb_structures()` | PDB/AlphaFold | BioPython PDBList |
| `synaptica.services.gene_service` | `rebuild_gene_list()` | Ensembl | REST API for sequences |
| `synaptica.services.citations_service` | `update_citations()` | PubMed | Entrez E-Utilities API |
| `synaptica.annotations.clinvar` | `download_clinvar_xml()` + `build_database()` | NCBI FTP | FTP + XML parsing to SQLite |

### Legacy Updater -- `synaptica.cli.update`

An older update script that predates the integrated `update_databases` CLI. Calls UniProt download, ClinVar routine, and citations update functions directly. Retained for backward compatibility.

---

## 11. Gene List Management -- `synaptica.services.gene_service`

**Purpose**: Maintains and regenerates the master gene list (`gene_list.csv`) that defines which genes are included in the pipeline.

**Gene List Format** (`gene_list.csv`):

| Column | Description | Example |
|--------|-------------|---------|
| `gene` | HGNC gene symbol | SCN1A |
| `ENSG` | Ensembl gene ID | ENSG00000144285 |
| `ENST` | Ensembl transcript ID (MANE Select) | ENST00000303395 |
| `ENSP` | Ensembl protein ID | ENSP00000303540 |
| `PDB` | PDB structure ID(s) | 6MOO |

**Regeneration Process**:
1. Reads the current gene list
2. For each gene, queries the Ensembl REST API for the latest sequence data
3. Fetches both the translated CDS (coding DNA sequence) and the annotated protein sequence
4. Compares them to verify consistency
5. Updates ENSG/ENST/ENSP identifiers if changed
6. Reports any discrepancies

---

## 12. Output Format & JSON Schema

Each variant produces an `annotations.json` file at:
```
{synaptica_path}/{gene}/{gene}_{refAA}_{pos}_{altAA}/annotations.json
```

### Top-Level Schema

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
    "vep_pmids": [...],
    "uniprot_pmids": [...],
    "functional_study_pmids": [...]
  },

  "associated_diseases": {
    "vep_phenotypes": [...],
    "omim": [...],
    "orphanet": [...]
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
    "orphanet": [...],
    "omim": [...],
    "diseases_db": {
      "textmining": [...],
      "knowledge": [...]
    },
    "clingen": {
      "validity": [...],
      "actionability": [...]
    }
  },

  "related_variants": {
    "structural_neighbors": [...],
    "domain_variants": [...],
    "position_variants": [...]
  },

  "treatment": {
    "treatment_history": [...],
    "effective_treatments": [...],
    "clinical_outcomes": [...]
  },

  "drugs": {
    "iuphar_interactions": [...]
  },

  "expression": {
    "tissue_expression": {...},
    "brain_expression": {...},
    "svg_paths": {
      "tissue_svg": "figures/tissue_expression.svg",
      "brain_svg": "figures/brain_expression.svg"
    }
  },

  "subcellular": {
    "locations": [...],
    "svg_path": "figures/subcellular.svg"
  }
}
```

### Report Panel Documentation

The file `helpers/variant_interpreter_documentation.json` provides a human-readable description of each panel in the final report, including what each section means and how to interpret the values. This is used by the downstream report rendering system.

---

## 13. Caching Architecture

Every annotation module follows a **load-once, lookup-many** pattern. This is critical for performance when processing hundreds of thousands of variants per gene.

### Cache Initialization Timeline

```
Import time (module load):
  |
  |-- synaptica.annotations.vep.service
  |     -> Reads combined_vep_output_across_splits.csv (~millions of rows)
  |     -> Builds dict: {variant_id: {scores, consequence, ...}}
  |
  |-- synaptica.annotations.uniprot.service
  |     -> For each gene: parses {gene}.xml
  |     -> Builds 3 caches: gene_info, features, disease
  |
  |-- synaptica.annotations.clinvar.service
  |     -> Connects to Synaptica.db
  |     -> Loads all variants grouped by (gene, position)
  |
  |-- synaptica.annotations.related_variants.service
  |     -> Loads all AAN pickle files (one per gene)
  |     -> References clinvar cache
  |     -> References uniprot features cache (for domain info)
  |
  |-- synaptica.annotations.functional_predictions.service
  |     -> Reads bosselman parquet -> dict
  |     -> Reads mission CSV -> dict
  |     -> Reads literature TSV -> dict
  |
  |-- synaptica.annotations.drugs.service
  |     -> Reads interactions.csv -> filtered DataFrame
  |
  |-- synaptica.annotations.expression.service
  |     -> Reads 7+ HPA TSV files -> DataFrames
  |
  |-- synaptica.annotations.diseases.service
  |     -> Reads per-gene TSV files + Disease Ontology OBO
  |     -> Builds depth lookup for DO terms
  |
  |-- synaptica.annotations.litvar.service
  |     -> Builds/loads gene->byte-offset index
  |
  |-- synaptica.annotations.treatment.service
  |     -> Reads treatment CSV -> dict
  |
  |-- synaptica.annotations.medgen.service
  |     -> Reads 3 mapping files -> dicts
  |
  |-- synaptica.annotations.clingen.service
  |     -> Downloads/parses CSV + 2 JSON files -> dicts
  |
  Runtime (per-variant):
    -> All lookups are O(1) dictionary hits
    -> No file I/O, no API calls, no database queries
    -> Typical per-variant annotation time: < 100ms
```

### Memory Footprint

The cache-everything approach means the pipeline requires significant RAM at startup. Approximate sizes:
- VEP output cache: several GB (millions of variants x multiple fields)
- ClinVar cache: hundreds of MB (all variants for all genes)
- AAN pickle files: tens of MB per gene (graph structures)
- HPA expression data: hundreds of MB (multiple tissue/cell-type matrices)
- All other caches: < 100 MB combined

---

## 14. Report Generation (Text Production)

The `text_production/` directory contains the downstream report rendering pipeline that transforms JSON annotations into formatted PDF case reports.

### Report Templates (Scribus)
- `Case_Report_Final_v1.sla` through `v4.sla` - Scribus desktop publishing templates
- These define the visual layout, typography, and structure of the final patient report
- Versions track design iterations (v1 = initial, v4 = latest)

### PDF Outputs
- `Case_Report_Final_v1.pdf` through `v4.pdf` - Rendered PDFs from the templates
- `Case_Report_Empty.pdf` - Blank template for manual filling

### Utilities
- `merge_pdf.py` - Merges multiple PDF files using PyPDF2 (used to combine multi-page reports)
- `pdf_adder.py` - Adds papers to a Zotero group library by PMID using the `pyzotero` library (for reference management)

### Progress Tracking
- `progress_tracking/` - Contains interim case reports and milestone documents tracking report development

---

## 15. Helper Scripts & Quality Control

### helpers/get_coding_sequence.py
Retrieves coding DNA sequences from the Ensembl REST API. Used to verify that CDS translations match protein sequences.

### helpers/VEP_quality_control.py
Quality control script for VEP output across the 10 processing splits:
- Counts lines in each split's output files (VCF, TXT, CSV)
- Uses parallel execution (`concurrent.futures.ThreadPoolExecutor`) for speed
- Validates that VEP input and output line counts match
- Checks amino acid position consistency between input variants and VEP results

### helpers/uniprot_error_report.py
Extracts unique gene names from error log files (format: `GENE_AA_POS_AA`). Used to identify which genes had processing failures.

### helpers/variant_interpreter_documentation.json
JSON documentation of every panel in the generated report. Describes:
- **variant_overview**: Basic variant info from UniProt, VEP, Ensembl
- **variant_literature**: Scientific publications from LitVar2, VEP, UniProt
- **residue_impact**: BLOSUM62, Grantham, Miyata, Sneath distance metrics
- **pathogenicity_predictions**: AlphaMissense, SIFT, CADD, PolyPhen, REVEL, MutationAssessor
- **functional_impact**: Bosselman, MissION, Literature predictions
- **gene_disease_overview**: Orphanet, OMIM, DISEASES, ClinGen
- **related_variants**: Structural neighbors, domain co-location, ClinVar
- **treatment**: Treatment history from published case reports

### helpers/QC_13_03_2025.txt
Checklist documenting the file inventory across 10 VEP processing splits, listing all output files and their line counts for verification.

---

## 16. Archive: Research & Exploratory Scripts

The `Archive/` directory contains research scripts used during pipeline development. These are not part of the production pipeline but document the analytical approaches explored.

### Protein-Protein Interaction Analysis
- **PPI.py** - Analyzes BioGRID and STRING protein-protein interaction networks. Calculates pairwise protein distances, performs hierarchical clustering, and generates heatmap visualizations.
- **intact.py** - Parses IntAct protein interaction files (tab-delimited format).

### Gene Ontology & Pathway Analysis
- **go_similarity.py** - Computes pairwise Gene Ontology similarity between genes using weighted Jaccard similarity on GO term annotations (from GAF files).
- **kegg_mapping.py** - Maps genes to KEGG pathways using the BioServices KEGG API.
- **qt_enrichment.py** - Quantifies tissue and cell-type enrichment using HPA data, focusing on CNS expression.

### Brain Expression Research
- **siletti_access.py** / **siletti_notebook.py** - Access the Allen Brain Cell Atlas (Siletti et al. 2023) data for neuron-specific gene expression. These exploratory scripts led to the production `synaptica.annotations.expression.service` brain expression module.

### External API Integration
- **Alamut_API.py** - Early prototype for Alamut variant annotation API integration.
- **get_metadata.py** - Variant metadata retrieval using Ensembl VEP REST API (predecessor to the batch VEP approach).

### Gene Panel Selection
- **GeneSelection/gene_list.py** - Analysis script that compared gene panels from 14 different genetic testing laboratories (BlueprintGenetics, Centogene, GeneDX, etc.) to identify the most represented epilepsy genes, forming the basis for the Synaptica gene panel.

### Case Study
- **Sweder_missense/** - Analysis of a specific case with gene variant pairs, filtering by PPI proximity, epilepsy relevance, absence in controls, and enriching with phenotype and CADD scores.

---

## 17. Dependencies & Requirements

### Python Packages (from requirements.txt)

| Package | Purpose |
|---------|---------|
| `pandas` | Data manipulation and CSV/TSV handling |
| `numpy` | Numerical operations |
| `matplotlib` | Plotting (used in Archive scripts) |
| `biopython` | PDB downloads, sequence handling |
| `requests` | HTTP API calls |
| `pyyaml` | YAML configuration parsing |
| `lxml` | XML parsing |
| `tqdm` | Progress bars |
| `biographs` | Amino acid network construction from PDB structures |
| `pard` | Protein Analysis of Residue Distances (BLOSUM, Grantham, etc.) |
| `selenium` | Browser automation for ClinicalTrials.gov |
| `PyPDF2` | PDF merging |
| `pyzotero` | Zotero reference management API |

### External Tools
- **Ensembl VEP** - Variant Effect Predictor (local installation at `/home/artoghrul/ensembl-vep/vep`)
- **Chrome/ChromeDriver** - For Selenium-based clinical trials download
- **SQLite3** - Database engine (Python standard library)

### System Requirements
- Linux (tested on various distributions)
- Shared NFS mount at `/mnt/data/ReportDatabase/` (or custom path via config)
- Sufficient RAM for cache loading (estimated 8-16 GB)
- Python 3.10+

---

## 18. Complete Data Flow Diagram

```
                          ┌─────────────────────────┐
                          │   gene_list.csv          │
                          │  (curated gene panel)    │
                          └─────────┬───────────────┘
                                    │
                    ┌───────────────▼───────────────┐
                    │  generate_all_possible_        │
                    │  missense_variants()           │
                    │  (synaptica.annotations.vep.service)            │
                    └───────────────┬───────────────┘
                                    │
                    ┌───────────────▼───────────────┐
                    │  VEP Processing (10 splits)    │
                    │  Ensembl VEP + plugins          │
                    │  (AlphaMissense, CADD, SIFT,   │
                    │   PolyPhen, REVEL, MutAssess)  │
                    └───────────────┬───────────────┘
                                    │
                    ┌───────────────▼───────────────┐
                    │  combined_vep_output.csv       │
                    │  (merged VEP results)          │
                    └───────────────┬───────────────┘
                                    │
              ┌─────────────────────▼─────────────────────┐
              │           batch_master()                    │
              │        (synaptica.core.pipeline)                │
              │                                            │
              │  For each gene in gene_list:               │
              │    For each variant:                        │
              │      master(gene, refAA, pos, altAA)       │
              └──────────────────┬────────────────────────┘
                                 │
           ┌─────────────────────▼─────────────────────┐
           │              master() calls:               │
           │                                            │
           │  ┌──────────┐ ┌──────────┐ ┌──────────┐  │
           │  │   VEP    │ │ UniProt  │ │ ClinVar  │  │
           │  │ scores & │ │ features │ │ variants │  │
           │  │ conseq.  │ │ domains  │ │ signif.  │  │
           │  └──────────┘ └──────────┘ └──────────┘  │
           │                                            │
           │  ┌──────────┐ ┌──────────┐ ┌──────────┐  │
           │  │ Related  │ │ Residue  │ │ Func.    │  │
           │  │ Variants │ │ Distance │ │ Impact   │  │
           │  │ (AAN+    │ │ (BLOSUM, │ │(Bossel., │  │
           │  │  domain) │ │ Grantham)│ │ Mission) │  │
           │  └──────────┘ └──────────┘ └──────────┘  │
           │                                            │
           │  ┌──────────┐ ┌──────────┐ ┌──────────┐  │
           │  │  IUPHAR  │ │  HPA     │ │Subcell.  │  │
           │  │  Drugs   │ │ Express. │ │Location  │  │
           │  │          │ │ + SVGs   │ │ + SVG    │  │
           │  └──────────┘ └──────────┘ └──────────┘  │
           │                                            │
           │  ┌──────────┐ ┌──────────┐ ┌──────────┐  │
           │  │ Jensen   │ │ ClinGen  │ │ LitVar2  │  │
           │  │ DISEASES │ │ Validity │ │Literature│  │
           │  │ DB       │ │          │ │          │  │
           │  └──────────┘ └──────────┘ └──────────┘  │
           │                                            │
           │  ┌──────────┐ ┌──────────┐                │
           │  │Treatment │ │ MedGen   │                │
           │  │ History  │ │Nomenclat.│                │
           │  └──────────┘ └──────────┘                │
           └──────────────────┬────────────────────────┘
                              │
              ┌───────────────▼───────────────┐
              │       annotations.json         │
              │  {gene}/{gene}_{AA}_{pos}_{AA} │
              │  + SVG figures                  │
              └───────────────┬───────────────┘
                              │
              ┌───────────────▼───────────────┐
              │    Post-Processing              │
              │  (synaptica.services.annotation_service) │
              │                                 │
              │  - Extract all PMIDs            │
              │  - Fetch citations (PubMed)     │
              │  - Disease coverage stats       │
              │  - Compress to .json.gz         │
              └───────────────┬───────────────┘
                              │
              ┌───────────────▼───────────────┐
              │    Report Rendering             │
              │   (text_production/)            │
              │                                 │
              │  - Scribus templates            │
              │  - PDF generation               │
              │  - Zotero reference import      │
              └───────────────────────────────┘
```

### Data Source Update Flow

```
update_databases()
        │
        ├── IUPHAR ──────── HTTP ──────── interactions.csv
        ├── ClinGen ─────── HTTP ──────── validity CSV + actionability JSONs
        ├── Jensen DISEASES  HTTP/API ─── per-gene TSVs
        ├── Disease Ontology HTTP ──────── HumanDO.obo
        ├── MedGen ──────── NCBI FTP ──── mapping files
        ├── HPO ─────────── HTTP ──────── hp.obo
        ├── Subcellular ─── HTTP ──────── subcell.txt
        ├── HPA ─────────── HTTP ──────── 7+ TSV files
        ├── LitVar2 ─────── NCBI FTP ──── litvar2_variant.jsonl + index
        ├── ClinicalTrials  Selenium ──── ctg-studies.json
        ├── PDB ─────────── BioPython ─── .pdb structure files
        ├── Gene List ───── Ensembl API ── gene_list.csv
        ├── Citations ───── PubMed API ─── citations.db
        └── ClinVar ─────── NCBI FTP ──── XML → Synaptica.db
```

---

## Summary

The Synaptica ReportGeneration pipeline is a large-scale bioinformatics system that:

1. **Generates** all possible missense variants for a curated panel of epilepsy-related ion channel genes
2. **Annotates** each variant with data from 13+ external databases and prediction tools
3. **Produces** structured JSON files and SVG visualizations for each variant
4. **Supports** clinical variant interpretation following ACMG-AMP guidelines
5. **Manages** local database mirrors with automated update routines
6. **Renders** final PDF case reports via Scribus templates

The system processes on the order of **hundreds of thousands of variants** across all genes, with the cache-first architecture enabling sub-100ms per-variant annotation after the initial startup loading phase.


## Structure

synaptica-reportgeneration/
│
├── README.md
├── LICENSE
├── pyproject.toml
├── requirements.txt
├── .env.example
├── .gitignore
│
├── docs/
│   ├── PIPELINE.md
│   ├── architecture.md
│   ├── data_flow.md
│   ├── json_schema.md
│   └── deployment.md
│
├── config/
│   ├── base.yaml
│   ├── development.yaml
│   ├── production.yaml
│   └── test.yaml
│
├── scripts/
│   ├── run_batch.py
│   ├── run_single_variant.py
│   ├── update_databases.py
│   └── compress_outputs.py
│
├── src/
│   └── synaptica/
│       │
│       ├── __init__.py
│       │
│       ├── core/
│       │   ├── master.py
│       │   ├── batch_runner.py
│       │   ├── checkpoint.py
│       │   └── json_builder.py
│       │
│       ├── annotations/
│       │   ├── __init__.py
│       │   │
│       │   ├── vep/
│       │   │   ├── generator.py
│       │   │   ├── parser.py
│       │   │   ├── matcher.py
│       │   │   └── service.py
│       │   │
│       │   ├── uniprot/
│       │   │   ├── parser.py
│       │   │   ├── cache.py
│       │   │   └── service.py
│       │   │
│       │   ├── clinvar/
│       │   │   ├── downloader.py
│       │   │   ├── database.py
│       │   │   └── service.py
│       │   │
│       │   ├── clingen/
│       │   ├── diseases/
│       │   ├── medgen/
│       │   ├── hpo/
│       │   ├── litvar/
│       │   ├── expression/
│       │   ├── subcellular/
│       │   ├── drugs/
│       │   ├── pdb/
│       │   ├── clinical_trials/
│       │   ├── functional_predictions/
│       │   ├── residue_metrics/
│       │   ├── related_variants/
│       │   └── treatment/
│       │
│       ├── databases/
│       │   ├── sqlite.py
│       │   ├── schema.sql
│       │   └── migrations/
│       │
│       ├── figures/
│       │   ├── tissue_svg.py
│       │   ├── brain_svg.py
│       │   └── subcellular_svg.py
│       │
│       ├── models/
│       │   ├── variant.py
│       │   ├── gene.py
│       │   ├── annotation.py
│       │   └── json_schema.py
│       │
│       ├── utils/
│       │   ├── config.py
│       │   ├── logging.py
│       │   ├── file_io.py
│       │   ├── gzip_utils.py
│       │   └── parallel.py
│       │
│       └── analysis/
│           ├── statistics.py
│           ├── coverage.py
│           └── pmid_extractor.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── outputs/
│
├── tests/
│   ├── test_vep.py
│   ├── test_clinvar.py
│   ├── test_master.py
│   └── test_json_schema.py
│
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
│
└── notebooks/
    ├── expression_analysis.ipynb
    └── variant_statistics.ipynb
