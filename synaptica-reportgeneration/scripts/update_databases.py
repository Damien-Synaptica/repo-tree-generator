#!/usr/bin/env python3
"""Database update script - update external databases."""

import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from synaptica.cli.update import run_update
from synaptica.utils.logging import setup_logging

setup_logging()


def main():
    parser = argparse.ArgumentParser(description="Update external databases")
    parser.add_argument(
        "data_sources",
        nargs="*",
        help="Data sources to update (default: all)",
    )
    parser.add_argument(
        "--list",
        "-l",
        action="store_true",
        help="List available data sources and exit",
    )
    parser.add_argument(
        "--skip-large",
        action="store_true",
        help="Skip large downloads (clinvar, clinical_trials, litvar)",
    )

    args = parser.parse_args()

    class Namespace:
        command = "update"
        data_sources = args.data_sources
        list = args.list
        skip_large = args.skip_large

    ns = Namespace()
    return run_update(ns)


if __name__ == "__main__":
    sys.exit(main())
