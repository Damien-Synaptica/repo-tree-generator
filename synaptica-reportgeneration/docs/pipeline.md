# Pipeline Walkthrough

## Step 1: Gene List

The pipeline operates on a curated panel of epilepsy-related ion channel genes defined in `gene_list.csv`:

| Column | Example |
|--------|---------|
| gene | SCN1A |
| ENSG | ENSG00000144285 |
| ENST | ENST00000303395 (MANE Select) |
| ENSP | ENSP00000303540 |
| PDB | 6MOO |

## Step 2: Variant Generation

`generate_all_possible_missense_variants()` in the VEP module:
1. Fetches CDS for each gene from Ensembl
2. Iterates every codon, mutates each nucleotide position to 3 alternatives
3. Translates mutant codon, keeps only missense changes
4. Also generates DNVs (2 positions mutated) and TNVs (3 positions)
5. Outputs `All_SNVs_All_Genes.csv`

## Step 3: VEP Processing

Variants are split into 10 shards for parallel Ensembl VEP submission:
- VEP plugins: AlphaMissense, CADD, REVEL, SIFT, PolyPhen-2, MutationAssessor
- Results merged into `combined_vep_output_across_splits.csv`
- Only MANE Select transcript annotations are used

## Step 4: Batch Annotation

`batch_master()` iterates:
```
For each gene in gene_list:
  For each variant in All_SNVs_All_Genes (filtered to gene):
    Skip if annotations.json exists
    Call annotate_variant(gene, ref_aa, pos, alt_aa)
    Save annotations.json + SVGs
  Save checkpoint
```

## Step 5: Per-Variant Annotation

`annotate_variant()` calls all 18 registered modules:

1. **VEP** -- Consequence, scores, gnomAD AF, rsID
2. **UniProt** -- Gene info, features at position, disease associations
3. **ClinVar** -- Clinical significance, accessions
4. **Related Variants** -- Structural neighbors, domain co-location, same position
5. **Residue Metrics** -- BLOSUM62, Grantham, Miyata, Sneath
6. **Functional Predictions** -- Bosselman LOF/GOF, MissION GOF, Literature
7. **IUPHAR Drugs** -- Drug-target interactions
8. **Expression** -- Tissue RNA + brain single-nuclei + SVGs
9. **Subcellular** -- Location terms + SwissBioPics SVG
10. **Jensen DISEASES** -- Text-mined + knowledge associations
11. **ClinGen** -- Gene-disease validity + actionability
12. **LitVar2** -- PubMed IDs mentioning the variant
13. **Treatment** -- Published treatment history
14. **MedGen** -- Name resolution for disease IDs
15. **HPO** -- Phenotype term lookup
16. **PDB** -- Structure file availability
17. **Clinical Trials** -- Related trials
18. **Citations** -- PubMed metadata

## Step 6: Post-Processing

After batch completion:
- Extract all PMIDs from annotations → fetch citation metadata
- Compute disease/annotation coverage statistics
- Compress all `annotations.json` to `.json.gz`

## Step 7: Report Generation

Downstream Scribus templates render the JSON into formatted PDF case reports.
