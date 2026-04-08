"""Synaptica Pipeline Management Tool.

Provides interactive commands for updating databases and checking
data path integrity. Uses the standard pipeline initialization.
"""

import argparse
import sys

from synaptica.core.pipeline import PipelineContext
from synaptica.utils.logging import get_logger

logger = get_logger("cli.manage")


def main():
    parser = argparse.ArgumentParser(
        description="Synaptica Pipeline Management Tool",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # --- Update Command ---
    update_parser = subparsers.add_parser("update", help="Run database updaters")
    update_parser.add_argument(
        "--source",
        type=str,
        nargs="+",
        help="Specific updater(s) to run. Leave empty for all.",
    )
    update_parser.add_argument(
        "--list",
        action="store_true",
        help="List all available updaters",
    )

    # --- Check Command ---
    subparsers.add_parser("check", help="Verify local data paths")

    args = parser.parse_args()

    # 1. Initialize Pipeline
    try:
        ctx = PipelineContext()
        ctx.initialize_for_update()
        available_updaters = ctx.registry.all_updaters()
    except Exception as e:
        logger.error("Could not initialize pipeline: %s", e)
        sys.exit(1)

    # 2. Command Logic
    if args.command == "update":
        if args.list:
            print("\nAvailable updaters:")
            for name in sorted(available_updaters):
                print(f"  - {name}")
            return

        targets = args.source if args.source else list(available_updaters)

        # Validation
        invalid = [t for t in targets if t not in available_updaters]
        if invalid:
            logger.error("Unknown updater(s): %s", ", ".join(invalid))
            sys.exit(1)

        logger.info("Starting updates (%d tasks)", len(targets))
        for name in targets:
            logger.info("Running updater: %s", name)
            try:
                ctx.registry.run_updater(name)
                logger.info("Completed: %s", name)
            except Exception:
                logger.exception("Updater '%s' failed", name)
        logger.info("All updates finished")

    elif args.command == "check":
        print("\n--- Path Integrity Check ---")
        paths_to_check = {
            "Synaptica Root": ctx.synaptica_path,
            "Gene List": ctx.gene_list_path,
            "VEP Directory": ctx.vep_path,
        }

        all_ok = True
        for label, path in paths_to_check.items():
            exists = path.exists()
            status = "EXISTS" if exists else "MISSING"
            if not exists:
                all_ok = False
            print(f"  {label:20s} [{status:7s}] {path}")
        print("----------------------------\n")
        if not all_ok:
            sys.exit(1)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
