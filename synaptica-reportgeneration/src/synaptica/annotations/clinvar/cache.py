"""ClinVar data cache.

Loads ClinVar variants lazily - only loading variants for genes in the
gene list, and only when needed. Uses indexed SQLite queries for speed.
"""

from collections import defaultdict
from pathlib import Path

from synaptica.caching.memory_cache import MemoryCache
from synaptica.persistence.sqlite import execute_query
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.clinvar.cache")


def load_clinvar_cache(clinvar_path: str, gene_list: list[str] | None = None) -> tuple[MemoryCache, MemoryCache]:
    """Load ClinVar variants lazily for the specified genes.

    Variants are loaded on-demand for each gene, grouped by position
    and protein_change. This avoids loading all 8M+ variants at startup.

    Args:
        clinvar_path: Directory containing Synaptica.db.
        gene_list: Optional list of genes to load. If None, loads nothing
                   and relies on lazy loading when annotate is called.

    Returns:
        Tuple of (position_cache, protein_change_cache).
    """
    position_cache = MemoryCache("clinvar")
    protein_cache = MemoryCache("clinvar_protein")
    db_path = Path(clinvar_path) / "Synaptica.db"

    if not db_path.exists():
        logger.warning("ClinVar database not found: %s", db_path)
        return position_cache, protein_cache

    if gene_list:
        _load_genes_from_db(db_path, position_cache, protein_cache, gene_list)

    logger.info("ClinVar cache ready: %d genes loaded", position_cache.size)
    return position_cache, protein_cache


def _load_genes_from_db(
    db_path: Path, position_cache: MemoryCache, protein_cache: MemoryCache, genes: list[str]
) -> None:
    """Load variants for specified genes from database."""
    if not genes:
        return

    gene_data: dict[str, dict[int, list[dict]]] = defaultdict(lambda: defaultdict(list))
    gene_protein: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))

    placeholders = ",".join(["?"] * len(genes))
    query = f"SELECT * FROM Variants WHERE gene IN ({placeholders})"

    try:
        variants = execute_query(str(db_path), query, tuple(genes))
        logger.info("Loaded %d ClinVar variants for %d genes", len(variants), len(genes))

        for var in variants:
            gene = var.get("gene")
            if gene is None:
                continue

            position = var.get("position")
            if position is not None:
                gene_data[gene][position].append(var)

            protein_change = var.get("protein_change")
            if protein_change:
                gene_protein[gene][protein_change].append(var)

        for gene, pos_data in gene_data.items():
            position_cache.put(gene, dict(pos_data))

        for gene, prot_data in gene_protein.items():
            protein_cache.put(gene, dict(prot_data))

    except Exception as e:
        logger.warning("Failed to load ClinVar variants: %s", e)


def load_clinvar_cache_for_gene(
    db_path: Path, gene: str, position_cache: MemoryCache, protein_cache: MemoryCache
) -> None:
    """Lazy load variants for a single gene."""
    if position_cache.get(gene) is not None:
        return

    gene_data: dict[int, list[dict]] = defaultdict(list)
    gene_protein: dict[str, list[dict]] = defaultdict(list)

    try:
        variants = execute_query(str(db_path), "SELECT * FROM Variants WHERE gene = ?", (gene,))

        for var in variants:
            position = var.get("position")
            if position is not None:
                gene_data[position].append(var)

            protein_change = var.get("protein_change")
            if protein_change:
                gene_protein[protein_change].append(var)

        if gene_data:
            position_cache.put(gene, dict(gene_data))
        if gene_protein:
            protein_cache.put(gene, dict(gene_protein))

    except Exception as e:
        logger.warning("Failed to load ClinVar variants for %s: %s", gene, e)


def load_accessions_cache(clinvar_path: str, variation_ids: list[str] | None = None) -> MemoryCache:
    """Load ClinVar accessions, optionally filtered by variation_ids.

    Args:
        clinvar_path: Directory containing Synaptica.db.
        variation_ids: Optional list of variation_ids to load. If None,
                       loads all (can be slow).

    Returns:
        MemoryCache keyed by variation_id -> list of accession dicts.
    """
    cache = MemoryCache("clinvar_accessions")
    db_path = Path(clinvar_path) / "Synaptica.db"

    if not db_path.exists():
        return cache

    if variation_ids:
        _load_accessions_for_ids(db_path, cache, variation_ids)
    else:
        logger.warning("Loading all ClinVar accessions (can be slow). Consider providing variation_ids.")

    logger.info("ClinVar accessions cache: %d variations", cache.size)
    return cache


def _load_accessions_for_ids(db_path: Path, cache: MemoryCache, variation_ids: list[str]) -> None:
    """Load accessions for specified variation IDs."""
    if not variation_ids:
        return

    placeholders = ",".join(["?"] * len(variation_ids))
    query = f"SELECT * FROM ClinVarAccessions WHERE variation_id IN ({placeholders})"

    try:
        accessions = execute_query(str(db_path), query, tuple(variation_ids))
        logger.info("Loaded %d ClinVar accessions for %d variation IDs", len(accessions), len(variation_ids))

        acc_by_vid: dict[str, list[dict]] = defaultdict(list)
        for acc in accessions:
            v_id = acc.get("variation_id")
            if v_id:
                acc_by_vid[v_id].append(acc)

        for vid, accs in acc_by_vid.items():
            cache.put(vid, accs)

    except Exception as e:
        logger.warning("Failed to load ClinVar accessions: %s", e)
