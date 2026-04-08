"""File I/O utilities for reading/writing annotation data."""

import json
from pathlib import Path

import pandas as pd


def read_json(path: Path) -> dict:
    """Read a JSON file and return the parsed dictionary."""
    with open(path) as f:
        return json.load(f)


def write_json(data: dict, path: Path, indent: int = 2) -> None:
    """Write a dictionary to a JSON file, creating parent dirs if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)


def read_csv(path: Path, **kwargs) -> pd.DataFrame:
    """Read a CSV file into a pandas DataFrame."""
    return pd.read_csv(path, **kwargs)


def read_tsv(path: Path, **kwargs) -> pd.DataFrame:
    """Read a TSV file into a pandas DataFrame."""
    return pd.read_csv(path, sep="\t", **kwargs)


def read_gene_list(path: Path) -> pd.DataFrame:
    """Read the master gene list CSV.

    Expected columns: gene, ENSG, ENST, ENSP, PDB
    """
    return pd.read_csv(path)


def ensure_dir(path: Path) -> Path:
    """Create directory (and parents) if it doesn't exist. Returns the path."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def variant_dir(synaptica_path: str, gene: str, ref_aa: str, pos: int, alt_aa: str) -> Path:
    """Build the output directory path for a specific variant.

    Returns: {synaptica_path}/{gene}/{gene}_{ref_aa}_{pos}_{alt_aa}/
    """
    return Path(synaptica_path) / gene / f"{gene}_{ref_aa}_{pos}_{alt_aa}"


def annotation_path(synaptica_path: str, gene: str, ref_aa: str, pos: int, alt_aa: str) -> Path:
    """Build the annotations.json path for a specific variant."""
    return variant_dir(synaptica_path, gene, ref_aa, pos, alt_aa) / "annotations.json"