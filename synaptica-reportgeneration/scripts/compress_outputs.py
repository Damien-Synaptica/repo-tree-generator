#!/usr/bin/env python3
"""Compress script - compresses all annotation outputs to gzip."""

import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from synaptica.utils.config import get_config
from synaptica.utils.gzip_utils import compress_annotations_tree
from synaptica.utils.logging import setup_logging, get_logger

setup_logging()
logger = get_logger("compress_outputs")


def main():
    parser = argparse.ArgumentParser(description="Compress annotation outputs to gzip")
    parser.add_argument(
        "--keep",
        action="store_true",
        help="Keep original files after compression (default: yes)",
    )
    parser.add_argument(
        "--delete",
        action="store_true",
        help="Delete original files after compression",
    )
    parser.add_argument(
        "--path",
        type=str,
        help="Path to synaptica output directory (default: from config)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be compressed without doing it",
    )

    args = parser.parse_args()

    if args.delete:
        keep_original = False
    else:
        keep_original = True

    try:
        if args.path:
            synaptica_path = Path(args.path)
        else:
            config = get_config()
            synaptica_path = Path(config["synaptica_path"])

        if not synaptica_path.exists():
            logger.error("Path does not exist: %s", synaptica_path)
            return 1

        if args.dry_run:
            count = 0
            for json_file in synaptica_path.rglob("annotations.json"):
                gz_path = json_file.with_suffix(".json.gz")
                if gz_path.exists() and gz_path.stat().st_mtime >= json_file.stat().st_mtime:
                    continue
                count += 1
            logger.info("Would compress %d annotation files", count)
            return 0

        logger.info("Compressing annotations under: %s", synaptica_path)
        count = compress_annotations_tree(synaptica_path)
        logger.info("Compression complete: %d files compressed", count)
        return 0

    except Exception:
        logger.exception("Compression failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
