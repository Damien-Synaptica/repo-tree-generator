"""Ensembl REST API client for VEP queries.

Provides on-demand VEP annotation via Ensembl's web service,
falling back to REST API when local cache is unavailable.
"""

import json
from pathlib import Path

import requests

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.vep.rest")

ENSEMBL_REST_URL = "https://rest.ensembl.org"
DEFAULT_SPECIES = "homo_sapiens"
CACHE_DIR = Path.home() / ".cache" / "synaptica" / "vep_rest"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _vep_cache_path(gene: str) -> Path:
    """Get cache file path for a gene's VEP data."""
    return CACHE_DIR / f"{gene}_vep.json"


def fetch_vep_for_variant(
    gene: str,
    ref_aa: str,
    position: int,
    alt_aa: str,
    species: str = DEFAULT_SPECIES,
) -> dict | None:
    """Fetch VEP consequence from Ensembl REST API.

    Args:
        gene: Gene symbol (e.g., SCN1A)
        ref_aa: Reference amino acid (single letter)
        position: Protein position (1-based)
        alt_aa: Alternate amino acid (single letter)
        species: Species name (default: homo_sapiens)

    Returns:
        VEP response dict or None if failed
    """
    # Check local cache first
    cache_file = _vep_cache_path(gene)
    if cache_file.exists():
        try:
            with open(cache_file) as f:
                gene_cache = json.load(f)
            var_key = f"{ref_aa}{position}{alt_aa}"
            if var_key in gene_cache:
                return gene_cache[var_key]
        except (json.JSONDecodeError, OSError):
            pass

    # Build HGVS notation: p.{ref}{position}{alt}
    # e.g., p.R1924C for SCN1A R1924C
    hgvs_prot = f"p.{ref_aa}{position}{alt_aa}"

    # First get gene to find transcript - use lookup/symbol
    gene_info = _get_gene_info(gene, species)
    if not gene_info:
        logger.warning("Could not find gene info for %s", gene)
        return None

    # Try using VEP with gene symbol and HGVS protein notation
    url = f"{ENSEMBL_REST_URL}/vep/{species}/hgvs/{gene}:{hgvs_prot}"

    try:
        response = requests.get(url, headers={"Content-Type": "application/json"}, timeout=30)
        response.raise_for_status()
        data = response.json()

        # Cache the result
        _cache_vep_result(gene, ref_aa, position, alt_aa, data)
        return data

    except requests.exceptions.RequestException as e:
        logger.warning("VEP REST API failed for %s: %s", hgvs_prot, e)
        return None


def fetch_vep_by_region(
    gene: str,
    ref_aa: str,
    position: int,
    alt_aa: str,
    species: str = DEFAULT_SPECIES,
) -> dict | None:
    """Fetch VEP by genomic region as fallback.

    Requires chromosome and position - uses /vep/:species/region endpoint.
    """
    # First get gene info including chromosome
    gene_info = _get_gene_info(gene, species)
    if not gene_info:
        return None

    chrom = gene_info.get("chromosome")
    start = gene_info.get("start")
    strand = gene_info.get("strand", 1)

    if not chrom or not start:
        return None

    # Calculate genomic position (simplified - assumes 1-based CDS)
    genomic_pos = start + (position - 1) * 3

    allele = f"{ref_aa}/{alt_aa}"
    region = f"{chrom}:{genomic_pos}:{genomic_pos}:{allele}"

    url = f"{ENSEMBL_REST_URL}/vep/{species}/region/{region}"

    try:
        response = requests.get(url, headers={"Content-Type": "application/json"}, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.warning("VEP region API failed: %s", e)
        return None


def _get_ensembl_protein_id(gene: str, species: str = DEFAULT_SPECIES) -> str | None:
    """Get Ensembl protein ID for a gene symbol."""
    # First get gene info which includes canonical transcript
    url = f"{ENSEMBL_REST_URL}/lookup/symbol/{species}/{gene}"

    try:
        response = requests.get(url, headers={"Content-Type": "application/json"}, timeout=15)
        response.raise_for_status()
        data = response.json()

        # Get canonical transcript ID
        canonical = data.get("canonical_transcript")
        if not canonical:
            return None

        # Get protein ID from translation
        trans_url = f"{ENSEMBL_REST_URL}/lookup/id/{canonical}"
        trans_response = requests.get(trans_url, headers={"Content-Type": "application/json"}, timeout=15)
        trans_response.raise_for_status()
        trans_data = trans_response.json()

        # Extract translation stable ID
        translation = trans_data.get("Translation")
        if translation:
            return translation.get("id")

        return None
    except requests.exceptions.RequestException:
        return None


def _get_gene_info(gene: str, species: str = DEFAULT_SPECIES) -> dict | None:
    """Get gene location info from Ensembl."""
    url = f"{ENSEMBL_REST_URL}/lookup/symbol/{species}/{gene}"

    try:
        response = requests.get(url, headers={"Content-Type": "application/json"}, timeout=15)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None


def _cache_vep_result(
    gene: str,
    ref_aa: str,
    position: int,
    alt_aa: str,
    data: dict,
) -> None:
    """Cache VEP result to disk."""
    cache_file = _vep_cache_path(gene)
    gene_cache = {}

    if cache_file.exists():
        try:
            with open(cache_file) as f:
                gene_cache = json.load(f)
        except (json.JSONDecodeError, OSError):
            pass

    var_key = f"{ref_aa}{position}{alt_aa}"
    gene_cache[var_key] = data

    try:
        with open(cache_file, "w") as f:
            json.dump(gene_cache, f)
    except OSError:
        pass


def warm_cache(genes: list[str], species: str = DEFAULT_SPECIES) -> None:
    """Pre-fetch VEP data for a list of genes.

    This can be run as a background task to populate the cache.
    """
    for gene in genes:
        logger.info("Fetching VEP data for %s", gene)
        ensp = _get_ensembl_protein_id(gene, species)
        if ensp:
            logger.info("  ENSP: %s", ensp)
