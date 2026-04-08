"""Variant generation and lookup service."""

from pathlib import Path

import pandas as pd

from synaptica.domain.identifiers import VariantId
from synaptica.utils.file_io import read_csv
from synaptica.utils.logging import get_logger

logger = get_logger("service.variant")


def load_all_snvs(synaptica_path: str | Path) -> pd.DataFrame:
    """Load the All_SNVs_All_Genes.csv file."""
    path = Path(synaptica_path) / "All_SNVs_All_Genes.csv"
    return read_csv(path)


def get_variants_for_gene(synaptica_path: str | Path, gene: str) -> list[VariantId]:
    """Get all variant IDs for a specific gene."""
    df = load_all_snvs(synaptica_path)
    gene_df = df[df["gene"] == gene]

    return [
        VariantId(
            gene=row["gene"],
            ref_aa=row["original_aa"],
            position=int(row["position"]),
            alt_aa=row["substituted_aa"],
        )
        for _, row in gene_df.iterrows()
    ]


def count_variants_per_gene(synaptica_path: str | Path) -> dict[str, int]:
    """Return a dict of gene -> variant count."""
    df = load_all_snvs(synaptica_path)
    return df["gene"].value_counts().to_dict()