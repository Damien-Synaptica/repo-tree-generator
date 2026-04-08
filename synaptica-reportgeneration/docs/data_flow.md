# Data Flow

## End-to-End Pipeline

```
1. Gene List (gene_list.csv)
   |
   v
2. Variant Generation (webserver_vep.py)
   - For each gene: read CDS from Ensembl
   - Generate all possible SNVs (+ DNVs/TNVs)
   - Output: All_SNVs_All_Genes.csv
   |
   v
3. VEP Processing
   - Split variants into 10 shards
   - Submit to Ensembl VEP with plugins:
     AlphaMissense, CADD, REVEL, SIFT, PolyPhen-2, MutationAssessor
   - Merge results: combined_vep_output_across_splits.csv
   |
   v
4. Cache Initialization (at import time)
   - Load VEP output CSV → variant lookup dict
   - Parse UniProt XMLs → gene_info/features/disease caches
   - Load ClinVar SQLite → variants by (gene, position)
   - Load AAN pickles → amino acid network graphs
   - Load HPA TSVs → expression DataFrames
   - Load all other data sources → dicts
   |
   v
5. Batch Processing (batch_master)
   - For each gene in gene_list:
     - For each variant in All_SNVs_All_Genes:
       - Skip if annotations.json exists
       - Call master(gene, ref_aa, pos, alt_aa)
       - Save annotations.json + SVG figures
     - Save checkpoint
   |
   v
6. Post-Processing
   - Extract all PMIDs across annotations
   - Fetch citation metadata from PubMed
   - Compute disease coverage statistics
   - Compress to .json.gz
   |
   v
7. Report Rendering
   - Load annotations.json
   - Render via Scribus templates
   - Generate PDF case reports
```

## Data Source Update Flow

```
update_databases --data_sources all
  |
  +-- IUPHAR         HTTP download       interactions.csv
  +-- ClinGen        HTTP + API          validity CSV + actionability JSONs
  +-- Jensen DISEASES HTTP/API per gene  per-gene TSVs
  +-- Disease Ontology HTTP              HumanDO.obo
  +-- MedGen         NCBI FTP            mapping files
  +-- HPO            HTTP                hp.obo
  +-- Subcellular    HTTP                subcell.txt
  +-- HPA            HTTP                7+ TSV files
  +-- LitVar2        NCBI FTP            JSONL + byte-offset index
  +-- Clinical Trials Selenium           ctg-studies.json
  +-- PDB            BioPython           .pdb structure files
  +-- Gene List      Ensembl API         gene_list.csv
  +-- Citations      PubMed API          citations.db
  +-- ClinVar        NCBI FTP            XML → Synaptica.db
```
