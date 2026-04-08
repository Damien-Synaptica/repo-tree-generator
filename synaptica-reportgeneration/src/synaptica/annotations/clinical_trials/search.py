"""ClinicalTrials.gov fast JSON search.

Uses OS-level grep for fast text searching through the massive
ctg-studies.json file to find trials related to each gene.
"""

import json
import subprocess
from pathlib import Path

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.clinical_trials.search")


def fast_json_search(json_path: str, search_term: str) -> list[dict]:
    """Search the ClinicalTrials JSON for a term using grep.

    Uses OS-level grep for fast text searching, then extracts
    complete JSON objects at matching lines.

    Args:
        json_path: Path to ctg-studies.json.
        search_term: OR-pattern of gene name and synonyms.

    Returns:
        List of matching clinical trial JSON objects.
    """
    path = Path(json_path)
    if not path.exists():
        return []

    results = []

    try:
        proc = subprocess.run(
            ["grep", "-i", "-n", search_term, str(path)],
            capture_output=True,
            text=True,
            timeout=120,
        )

        for line in proc.stdout.splitlines():
            # Format: line_number:json_content
            parts = line.split(":", 1)
            if len(parts) < 2:
                continue
            try:
                obj = json.loads(parts[1])
                results.append(obj)
            except json.JSONDecodeError:
                continue

    except (subprocess.TimeoutExpired, FileNotFoundError):
        logger.warning("grep search failed for term: %s", search_term)

    return results


def search_all_genes(
    clinical_trial_path: str,
    genes: list[str],
    synonyms: dict[str, list[str]] | None = None,
    force: bool = False,
) -> None:
    """Search clinical trials for all genes and save results.

    Args:
        clinical_trial_path: Directory containing ctg-studies.json.
        genes: List of gene symbols.
        synonyms: Optional dict of gene -> list of synonyms.
        force: Re-search even if results exist.
    """
    base = Path(clinical_trial_path)
    json_path = base / "ctg-studies.json"
    results_dir = base / "gene_results"
    results_dir.mkdir(parents=True, exist_ok=True)

    if not json_path.exists():
        logger.warning("ctg-studies.json not found: %s", json_path)
        return

    for gene in genes:
        result_path = results_dir / f"{gene}_results.json"

        if result_path.exists() and not force:
            continue

        # Build OR search pattern: gene|synonym1|synonym2
        terms = [gene]
        if synonyms and gene in synonyms:
            terms.extend(synonyms[gene])
        pattern = "|".join(terms)

        results = fast_json_search(str(json_path), pattern)

        with open(result_path, "w") as f:
            json.dump(results, f, indent=2)

        logger.debug("Found %d trials for %s", len(results), gene)

    logger.info("Clinical trials search complete for %d genes", len(genes))


def load_gene_trials(clinical_trial_path: str) -> MemoryCache:
    """Load pre-searched clinical trial results into a cache.

    Args:
        clinical_trial_path: Directory containing gene_results/.

    Returns:
        MemoryCache keyed by gene -> list of trial dicts.
    """
    cache = MemoryCache("clinical_trials")
    results_dir = Path(clinical_trial_path) / "gene_results"

    if not results_dir.exists():
        return cache

    for result_file in results_dir.glob("*_results.json"):
        gene = result_file.stem.replace("_results", "")
        try:
            with open(result_file) as f:
                trials = json.load(f)
            cache.put(gene, trials)
        except (json.JSONDecodeError, OSError):
            logger.warning("Failed to load trials for %s", gene)

    logger.info("Loaded clinical trials for %d genes", cache.size)
    return cache
