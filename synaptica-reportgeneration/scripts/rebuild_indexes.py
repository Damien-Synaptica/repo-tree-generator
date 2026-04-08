#!/usr/bin/env python3
"""Rebuild search indexes (LitVar2 gene index, ClinVar SQLite, etc.).

Usage:
    python scripts/rebuild_indexes.py [--litvar] [--clinvar] [--all]
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from synaptica.utils.config import get_config
from synaptica.utils.logging import get_logger, setup_logging

logger = get_logger("rebuild_indexes")


def main() -> int:
    setup_logging()

    parser = argparse.ArgumentParser(description="Rebuild search indexes")
    parser.add_argument("--litvar", action="store_true", help="Rebuild LitVar2 gene index")
    parser.add_argument("--clinvar", action="store_true", help="Rebuild ClinVar SQLite database")
    parser.add_argument("--all", action="store_true", help="Rebuild all indexes")
    args = parser.parse_args()

    if not any([args.litvar, args.clinvar, args.all]):
        parser.print_help()
        return 1

    config = get_config()

    if args.litvar or args.all:
        logger.info("Rebuilding LitVar2 index...")
        try:
            from synaptica.annotations.litvar.index import build_gene_index

            build_gene_index(config)
            logger.info("LitVar2 index rebuilt")
        except Exception:
            logger.exception("LitVar2 index rebuild failed")

    if args.clinvar or args.all:
        logger.info("Rebuilding ClinVar database...")
        try:
            from synaptica.annotations.clinvar.database import build_database

            build_database(config)
            logger.info("ClinVar database rebuilt")
        except Exception:
            logger.exception("ClinVar database rebuild failed")

    return 0


if __name__ == "__main__":
    sys.exit(main())
