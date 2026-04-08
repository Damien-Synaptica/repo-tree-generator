# Deployment Guide

## System Requirements

- **OS**: Linux (tested on Ubuntu/Debian)
- **Python**: 3.8+
- **RAM**: 8-16 GB (for in-memory caches)
- **Disk**: Shared NFS mount with biological databases (~100 GB+)
- **Ensembl VEP**: Local installation
- **Chrome + ChromeDriver**: For ClinicalTrials.gov automation

## Deployment Targets

### internserver1 (Production)
- Mount: `/mnt/data/ReportDatabase/`
- Config: `config/production.yaml`
- VEP: `/home/artoghrul/ensembl-vep/vep`

### internpc (Development)
- Mount: `/mnt/internserver1_data/ReportDatabase/` (NFS remote)
- Config: `config/development.yaml`
- VEP: `/home/artoghrul/ensembl-vep/vep`

## Installation

```bash
# 1. Clone repository
git clone <repository-url>
cd synaptica-reportgeneration

# 2. Create virtual environment
python -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
# or:
pip install -e .

# 4. Configure environment
cp .env.example .env
# Edit .env with SYNAPTICA_ENV, REPORT_DATABASE_PATH, VEP_EXECUTABLE

# 5. Verify data mount
ls /mnt/data/ReportDatabase/
```

## Running a Batch

```bash
# Full batch (all genes, all variants)
python scripts/run_batch.py --run_type SNV

# Test mode (10 variants per gene)
python scripts/run_batch.py --test --test_number 10

# Resume interrupted batch
python scripts/run_batch.py --resume

# Jump to specific gene
python scripts/run_batch.py --jump_to KCNQ2
```

## Database Updates

```bash
# Update all (skip large downloads)
python scripts/update_databases.py --data_sources all --skip_large_updates

# Update specific sources
python scripts/update_databases.py --data_sources iuphar clingen hpa
```

## Docker

```bash
# Build
docker build -f docker/Dockerfile -t synaptica .

# Run with data mount
docker run -v /mnt/data/ReportDatabase:/data synaptica python scripts/run_batch.py
```

## Monitoring

- Checkpoint files: `{synaptica_path}/batch_checkpoint.json`
- Logs: `logs/synaptica.log`
- Progress: tqdm progress bars in stdout
