# Synaptica ReportGeneration -- Overview

## What is Synaptica ReportGeneration?

A bioinformatics pipeline for generating clinically relevant genetic variant annotation reports. It processes all possible missense variants across a curated panel of epilepsy-related ion channel genes and produces structured JSON annotations integrating data from 18 external biological databases.

## Who is it for?

Clinical geneticists, variant curators, and bioinformaticians performing variant interpretation following ACMG-AMP guidelines for epilepsy-related ion channel genes.

## What does it produce?

For every possible missense variant in the gene panel:

- **annotations.json** -- Structured JSON with pathogenicity predictions, disease associations, functional impact, drug interactions, expression data, literature references, and more
- **SVG figures** -- Tissue expression, brain expression, and subcellular localization visualizations
- **Compressed archives** -- gzip-compressed annotations for storage efficiency

## Key Numbers

- **18** annotation modules pulling from external databases
- **6** pathogenicity predictors (AlphaMissense, CADD, REVEL, SIFT, PolyPhen-2, MutationAssessor)
- **3** functional impact prediction sources (Bosselman MLT, MissION, Literature)
- **10** parallel VEP processing shards
- **< 100ms** per-variant annotation time after cache initialization
- **Hundreds of thousands** of variants processed per batch run

## Architecture at a Glance

```
Gene List --> Variant Generation --> VEP Processing --> Batch Orchestrator
                                                              |
                                                    18 Annotation Modules
                                                              |
                                                    annotations.json + SVGs
                                                              |
                                                    Post-Processing + PDF Reports
```

See [architecture.md](architecture.md) for detailed module design.
