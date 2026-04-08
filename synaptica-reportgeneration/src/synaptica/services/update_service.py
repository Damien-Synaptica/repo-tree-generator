"""Database update orchestration service."""

from synaptica.core.registry import registry
from synaptica.utils.logging import get_logger

logger = get_logger("service.update")

ALL_SOURCES = [
    "iuphar", "clingen", "diseases_db", "humando", "medgen",
    "hpo", "subcellular", "hpa", "litvar", "clinical_trials",
    "pdb", "gene_list", "citations", "clinvar",
]

LARGE_SOURCES = {"clinvar", "clinical_trials", "litvar"}


def update_databases(
    sources: list[str] | None = None,
    skip_large: bool = False,
) -> dict[str, bool]:
    """Update specified data sources. Returns a dict of source -> success."""
    if sources is None or "all" in sources:
        sources = ALL_SOURCES

    if skip_large:
        sources = [s for s in sources if s not in LARGE_SOURCES]

    results = {}
    for source in sources:
        updater = registry.get_updater(source)
        if updater is None:
            logger.warning("No updater for: %s", source)
            results[source] = False
            continue

        try:
            logger.info("Updating: %s", source)
            updater()
            results[source] = True
            logger.info("Done: %s", source)
        except Exception:
            logger.exception("Failed: %s", source)
            results[source] = False

    return results