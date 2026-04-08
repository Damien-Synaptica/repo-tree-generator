"""CLI handler for database updates."""

import argparse

from synaptica.core.pipeline import PipelineContext
from synaptica.core.registry import registry
from synaptica.utils.logging import get_logger

logger = get_logger("cli.update")

ALL_SOURCES = [
    "iuphar",
    "clingen",
    "diseases_db",
    "humando",
    "medgen",
    "hpo",
    "subcellular",
    "hpa",
    "litvar",
    "clinical_trials",
    "pdb",
    "gene_list",
    "citations",
    "clinvar",
    "uniprot",
    "aan",
    "vep_rest",
]

LARGE_SOURCES = {"clinvar", "clinical_trials", "litvar", "uniprot"}

SOURCE_GROUPS = {
    "all": "All data sources",
    "small": "All except large downloads",
    "large": "Only large downloads (clinvar, clinical_trials, litvar)",
    "annotations": "Gene annotations (iuphar, clingen, diseases_db, humando, medgen, hpo, subcellular, hpa, litvar, pdb, citations, clinvar)",
    "essential": "Essential updates (gene_list, citations)",
}


def list_sources() -> None:
    """Print available data sources."""
    print("\nAvailable data sources:")
    print("-" * 40)
    for source in ALL_SOURCES:
        size = "LARGE" if source in LARGE_SOURCES else ""
        print(f"  {source:20s} {size}")
    print()
    print("Source groups:")
    print("-" * 40)
    for group, desc in SOURCE_GROUPS.items():
        print(f"  {group:20s} - {desc}")
    print()


def run_update(args: argparse.Namespace) -> int:
    """Update one or more external databases."""
    if args.list:
        list_sources()
        return 0

    try:
        ctx = PipelineContext()
        ctx.initialize_for_update()

        sources = args.data_sources
        if not sources:
            sources = ["all"]

        resolved_sources = []
        for src in sources:
            if src in SOURCE_GROUPS and src != "all":
                if src == "small":
                    resolved_sources.extend([s for s in ALL_SOURCES if s not in LARGE_SOURCES])
                elif src == "large":
                    resolved_sources.extend(list(LARGE_SOURCES))
                elif src == "essential":
                    resolved_sources.extend(["gene_list", "citations"])
                elif src == "annotations":
                    resolved_sources.extend(ALL_SOURCES)
            elif src == "all":
                resolved_sources.extend(ALL_SOURCES)
            elif src in ALL_SOURCES:
                resolved_sources.append(src)
            else:
                logger.warning("Unknown source: %s", src)

        sources = list(dict.fromkeys(resolved_sources))

        if args.skip_large:
            sources = [s for s in sources if s not in LARGE_SOURCES]
            logger.info("Skipping large updates: %s", LARGE_SOURCES)

        logger.info("Updating data sources: %s", sources)

        for source in sources:
            updater = registry.get_updater(source)
            if updater is None:
                logger.warning("No updater registered for: %s", source)
                continue

            logger.info("Updating: %s", source)
            try:
                updater()
                logger.info("Completed: %s", source)
            except Exception:
                logger.exception("Failed to update: %s", source)

        return 0

    except Exception:
        logger.exception("Database update failed")
        return 1


def main() -> None:
    """Standalone entry point for synaptica-update."""
    import sys

    from synaptica.cli.main import build_parser

    parser = build_parser()
    args = parser.parse_args(["update"] + sys.argv[1:])
    sys.exit(run_update(args))
