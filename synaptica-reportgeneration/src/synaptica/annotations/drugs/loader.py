"""IUPHAR drug interaction data loader.

Reads the Guide to Pharmacology interactions.csv and provides
gene-level drug lookup.
"""

from pathlib import Path

import pandas as pd

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.drugs.loader")


def load_iuphar_data(iuphar_path: str) -> MemoryCache:
    """Load the IUPHAR interactions CSV into a MemoryCache keyed by gene.

    Args:
        iuphar_path: Path to interactions.csv.

    Returns:
        MemoryCache keyed by gene name.
    """
    cache = MemoryCache("iuphar_drugs")
    path = Path(iuphar_path)

    if not path.exists():
        logger.warning("IUPHAR interactions file not found: %s", path)
        return cache

    df = pd.read_csv(path, low_memory=False, skiprows=1)

    # Filter to human species
    species_col = "Target Species"
    if species_col in df.columns:
        df = df[df[species_col].str.contains("Human", case=False, na=False)]

    # Group by gene/target name
    gene_col = "Target Gene Symbol"
    ligand_col = "Ligand"
    ligand_type_col = "Ligand Type"
    action_col = "Action"
    approved_col = "Approved"
    selectivity_col = "Selectivity"
    endogenous_col = "Endogenous"
    primary_col = "Primary Target"

    for gene_name, group in df.groupby(gene_col):
        if pd.isna(gene_name):
            continue
        drugs = []
        for _, row in group.iterrows():
            ligand = row.get(ligand_col, "")
            if pd.isna(ligand) or str(ligand).strip() == "":
                continue
            drugs.append(
                {
                    "ligand": str(ligand),
                    "ligand_type": str(row.get(ligand_type_col, "")) if pd.notna(row.get(ligand_type_col)) else "",
                    "approved": str(row.get(approved_col, "")).lower() == "true"
                    if pd.notna(row.get(approved_col))
                    else False,
                    "action": str(row.get(action_col, "")) if pd.notna(row.get(action_col)) else "",
                    "affinity_value": row.get("pIC50", None),
                    "affinity_type": "pIC50",
                    "endogenous": str(row.get(endogenous_col, "")).lower() == "true"
                    if pd.notna(row.get(endogenous_col))
                    else False,
                    "primary_target": str(row.get(primary_col, "")).lower() == "true"
                    if pd.notna(row.get(primary_col))
                    else False,
                    "selectivity": str(row.get(selectivity_col, "")) if pd.notna(row.get(selectivity_col)) else "",
                }
            )
        if drugs:
            cache.put(str(gene_name), drugs)

    logger.info("Loaded IUPHAR data for %d gene targets", cache.size)
    return cache


def update_iuphar(iuphar_path: str) -> None:
    """Download the latest interactions.csv from Guide to Pharmacology."""
    import requests

    url = "https://www.guidetopharmacology.org/DATA/interactions.csv"
    path = Path(iuphar_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Downloading IUPHAR interactions from %s", url)
    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    path.write_bytes(resp.content)
    logger.info("IUPHAR update complete: %s", path)
