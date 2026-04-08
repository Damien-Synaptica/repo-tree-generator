"""Human Protein Atlas data loader.

Loads multiple HPA expression TSV files into gene-keyed caches
for tissue and brain expression lookups.
"""

from pathlib import Path
from functools import cache
import pandas as pd

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger, log_download_start, log_download_complete

logger = get_logger("annotations.expression.loader")


@cache
def load_tissue_expression_new(hpa_path: str) -> pd.DataFrame:
    path = Path(hpa_path) / "rna_tissue_consensus.tsv"
    df = pd.read_csv(path, sep='\t')
    logger.info("Loaded tissue expression for %d rows", df.shape[0])
    return df

def load_tissue_expression(hpa_path: str) -> MemoryCache:
    """Load RNA tissue consensus data.

    Args:
        hpa_path: Directory containing HPA data files.

    Returns:
        MemoryCache mapping gene -> dict of tissue -> nTPM value.
    """
    cache = MemoryCache("tissue_expression")
    path = Path(hpa_path) / "rna_tissue_consensus.tsv"

    if not path.exists():
        logger.warning("HPA tissue consensus not found: %s", path)
        return cache

    df = pd.read_csv(path, sep="\t")

    gene_col = "Gene name" if "Gene name" in df.columns else df.columns[1]
    tissue_col = "Tissue" if "Tissue" in df.columns else df.columns[2]
    ntpm_col = "nTPM" if "nTPM" in df.columns else df.columns[3]

    for gene, group in df.groupby(gene_col):
        tissue_data = {}
        for _, row in group.iterrows():
            tissue = str(row[tissue_col])
            ntpm = float(row[ntpm_col]) if pd.notna(row[ntpm_col]) else 0.0
            tissue_data[tissue] = ntpm
        cache.put(str(gene), tissue_data)

    logger.info("Loaded tissue expression for %d genes", cache.size)
    return cache


def load_brain_expression(hpa_path: str) -> MemoryCache:
    """Load brain single-nuclei cluster expression data.

    Args:
        hpa_path: Directory containing HPA data files.

    Returns:
        MemoryCache mapping gene -> dict with region_data and cell_type_data.
    """
    cache = MemoryCache("brain_expression")
    path = Path(hpa_path) / "brain_single_nuclei_cluster.tsv"

    if not path.exists():
        logger.warning("Brain single-nuclei data not found: %s", path)
        return cache

    df = pd.read_csv(path, sep="\t")

    gene_col = "Gene name" if "Gene name" in df.columns else df.columns[1]
    cluster_col = "Cluster" if "Cluster" in df.columns else df.columns[2]

    for gene, group in df.groupby(gene_col):
        region_data: dict[str, float] = {}
        cell_type_data: dict[str, dict] = {}

        for _, row in group.iterrows():
            cluster = str(row[cluster_col])
            ntpm = float(row.get("nTPM", row.get(df.columns[3], 0)))

            # Aggregate by brain region (simplified)
            region_data[cluster] = region_data.get(cluster, 0) + ntpm

            # Cell type details
            cell_type_data[cluster] = {
                "mean_expr": ntpm,
                "fraction": float(row.get("pTPM", row.get(df.columns[4], 0))) if len(df.columns) > 4 else 0,
            }

        cache.put(
            str(gene),
            {
                "region_data": region_data,
                "cell_type_data": cell_type_data,
            },
        )

    logger.info("Loaded brain expression for %d genes", cache.size)
    return cache


def update_hpa(hpa_path: str) -> None:
    """Download latest HPA data files."""
    import requests

    base = Path(hpa_path)
    base.mkdir(parents=True, exist_ok=True)

    files = {
        "rna_tissue_consensus.tsv": "https://v22.proteinatlas.org/download/rna_tissue_consensus.tsv.zip",
        "normal_tissue.tsv": "https://v22.proteinatlas.org/download/normal_tissue.tsv.zip",
        "rna_single_cell_type.tsv": "https://v22.proteinatlas.org/download/rna_single_cell_type.tsv.zip",
        "rna_brain_fantom.tsv": "https://v22.proteinatlas.org/download/rna_brain_fantom.tsv.zip",
        "rna_brain_hpa.tsv": "https://v22.proteinatlas.org/download/rna_pig_brain_hpa.tsv.zip",
        "rna_brain_gtex.tsv": "https://v22.proteinatlas.org/download/rna_brain_gtex.tsv.zip",
    }

    for filename, url in files.items():
        dest = base / filename
        log_download_start(logger, f"HPA {filename}", "~20MB")

        try:
            resp = requests.get(url, timeout=120, stream=True)
            resp.raise_for_status()

            if url.endswith(".zip"):
                import io
                import zipfile

                with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
                    for name in zf.namelist():
                        if name.endswith(".tsv"):
                            dest.write_bytes(zf.read(name))
                            break
            else:
                dest.write_bytes(resp.content)

            log_download_complete(logger, f"HPA {filename}", 1, 0)
        except requests.RequestException:
            logger.exception("Failed to download %s", url)

    brain_cell_types = [
        "Astrocytes",
        "Neurons",
        "Oligodendrocytes",
        "Microglia",
        "Endothelial cells",
        "Pericytes",
        "Schwann cells",
        "Ependymal cells",
        "Muller glia cells",
        "Pyramidal cells",
        "Granule cells",
        "Purkinje cells",
        "Bipolar cells",
        "Horizontal cells",
        "Amacrine cells",
        "Retinal ganglion cells",
        "Choroid plexus",
        "Pituitary",
        "Hypothalamus",
        "Cerebellum",
        "Cortex",
        "Hippocampus",
        "Thalamus",
        "Basal ganglia",
        "Midbrain",
        "Pons",
        "Medulla",
    ]

    single_cell_path = base / "rna_single_cell_type.tsv"
    brain_output_path = base / "brain_single_nuclei_cluster.tsv"

    if single_cell_path.exists() and not brain_output_path.exists():
        df = pd.read_csv(single_cell_path, sep="\t")
        if "Cell type" in df.columns:
            brain_df = df[df["Cell type"].str.contains("|".join(brain_cell_types), case=False, na=False)]
            if not brain_df.empty:
                brain_df.to_csv(brain_output_path, sep="\t", index=False)
                logger.info("Created brain_single_nuclei_cluster.tsv with %d rows", len(brain_df))

    logger.info("HPA update complete")


if __name__ == "__main__":
    hpa_path = "/mnt/internserver1_data/damien_test/Transcriptomics/HumanProteinAtlas/"
    load_tissue_expression_new(hpa_path)
    exit()
