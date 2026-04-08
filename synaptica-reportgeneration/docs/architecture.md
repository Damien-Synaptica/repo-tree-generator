# Architecture

## System Design

The pipeline follows a **load-once, lookup-many** architecture. All external databases are pre-loaded into memory at startup, enabling O(1) dictionary lookups during per-variant annotation.

## Layers

### CLI Layer (`src/synaptica/cli/`)
Entry points for batch processing, single-variant annotation, and database updates. Parses arguments and delegates to the core layer.

### Core Layer (`src/synaptica/core/`)
- **master.py** -- The central `annotate_variant()` function that calls all registered annotation modules
- **batch.py** -- Iterates over all genes and variants with checkpoint support
- **checkpoint.py** -- JSON-based save/resume for long batch runs
- **pipeline.py** -- Initializes config, logging, and registers all modules
- **registry.py** -- Module registry allowing the master to iterate without hard-coding imports

### Service Layer (`src/synaptica/services/`)
High-level services for annotation, gene management, variant lookup, database updates, and report generation. Wraps core functionality with validation.

### Annotation Modules (`src/synaptica/annotations/`)
17 independent modules, each following the same pattern:
1. Service class with `name` attribute and `annotate()` method
2. Data loaders/parsers for the specific external database
3. Cache layer for in-memory storage

### Domain Layer (`src/synaptica/domain/`)
Data classes for Gene, Variant, VariantAnnotation, identifiers, and enums.

### Persistence Layer (`src/synaptica/persistence/`)
SQLite utilities for ClinVar (Synaptica.db) and Citations (citations.db).

### Caching Layer (`src/synaptica/caching/`)
Memory cache, disk cache, and decorators supporting the load-once pattern.

### Figures (`src/synaptica/figures/`)
SVG generators for tissue expression, brain expression, and subcellular localization.

### Analysis (`src/synaptica/analysis/`)
Post-processing: PMID extraction, disease coverage stats, functional impact evaluation.

## Module Registration

At startup, `PipelineContext.initialize()` imports all annotation services and registers them with the `ModuleRegistry`. The master orchestrator iterates over `registry.all_modules()` to call each one.

## Configuration

YAML-based with environment overlays:
- `config/base.yaml` -- All keys with default paths
- `config/development.yaml` -- internpc overrides
- `config/production.yaml` -- internserver1 overrides
- `config/test.yaml` -- Test fixture paths

Environment auto-detected via `SYNAPTICA_ENV` env var or `socket.gethostname()`.
