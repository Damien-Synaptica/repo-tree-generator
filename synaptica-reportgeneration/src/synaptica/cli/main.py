"""Main CLI entry point with subcommands for batch, variant, and update."""

import argparse
import sys

from synaptica.version import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="synaptica",
        description="Synaptica ReportGeneration -- Clinical variant annotation pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Update all databases
  synaptica update

  # Update specific databases
  synaptica update iuphar clingen hpo

  # Update all except large ones
  synaptica update --skip-large

  # List available update sources
  synaptica update --list

  # Annotate a single variant
  synaptica variant --gene-name CACNA1A --original-aa R --position 1924 --substituted-aa C

  # Run batch processing
  synaptica batch --test

  # Check paths
  synaptica check
        """,
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # batch_master
    batch_parser = subparsers.add_parser(
        "batch",
        help="Run full batch processing across all genes",
        description="Process all genes in the gene list for variant annotation",
    )
    batch_parser.add_argument(
        "--run-type",
        dest="run_type",
        default="SNV",
        choices=["SNV", "DNV", "TNV"],
        help="Type of variants to process (default: SNV)",
    )
    batch_parser.add_argument(
        "--test",
        action="store_true",
        help="Enable test mode with limited genes",
    )
    batch_parser.add_argument(
        "--test-number",
        dest="test_number",
        type=int,
        default=10,
        help="Number of genes for test mode (default: 10)",
    )
    batch_parser.add_argument(
        "--jump-to",
        dest="jump_to",
        type=str,
        default=None,
        help="Skip to a specific gene by name",
    )
    batch_parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume from checkpoint",
    )

    # test_script (single variant)
    variant_parser = subparsers.add_parser(
        "variant",
        help="Annotate a single variant",
        description="Annotate a single amino acid substitution",
    )
    variant_parser.add_argument(
        "--gene-name",
        required=True,
        help="Gene name (e.g., CACNA1A)",
    )
    variant_parser.add_argument(
        "--original-aa",
        required=True,
        dest="original_aa",
        help="Original amino acid (single letter)",
    )
    variant_parser.add_argument(
        "--position",
        type=int,
        required=True,
        help="Amino acid position",
    )
    variant_parser.add_argument(
        "--substituted-aa",
        required=True,
        dest="substituted_aa",
        help="Substituted amino acid (single letter)",
    )

    # update_databases
    update_parser = subparsers.add_parser(
        "update",
        help="Update external databases",
        description="Download and update external biological databases",
    )
    update_parser.add_argument(
        "data_sources",
        nargs="*",
        help="Data sources to update (default: all)",
    )
    update_parser.add_argument(
        "--list",
        "-l",
        action="store_true",
        help="List available data sources and exit",
    )
    update_parser.add_argument(
        "--skip-large",
        action="store_true",
        help="Skip large downloads (clinvar, clinical_trials, litvar)",
    )

    # compress
    subparsers.add_parser(
        "compress",
        help="Compress annotations to gzip",
        description="Compress all annotations.json files to .json.gz",
    )

    # check
    subparsers.add_parser(
        "check",
        help="Verify local data paths",
        description="Check that required directories and files exist",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 1

    if args.command == "batch":
        from synaptica.cli.batch import run_batch

        return run_batch(args)

    if args.command == "variant":
        from synaptica.cli.variant import run_variant

        return run_variant(args)

    if args.command == "update":
        from synaptica.cli.update import run_update

        return run_update(args)

    if args.command == "compress":
        from synaptica.utils.config import get_config
        from synaptica.utils.gzip_utils import compress_annotations_tree
        from synaptica.utils.logging import get_logger, setup_logging
        from pathlib import Path

        setup_logging()
        logger = get_logger("compress")
        config = get_config()
        synaptica_path = Path(config["synaptica_path"])
        logger.info("Compressing annotations under: %s", synaptica_path)
        count = compress_annotations_tree(synaptica_path)
        logger.info("Done: %d files compressed", count)
        return 0

    if args.command == "check":
        from synaptica.core.pipeline import PipelineContext

        ctx = PipelineContext()
        paths = {
            "Synaptica Root": ctx.synaptica_path,
            "Gene List": ctx.gene_list_path,
            "VEP Directory": ctx.vep_path,
        }
        all_ok = True
        for label, path in paths.items():
            exists = path.exists()
            status = "OK" if exists else "MISSING"
            if not exists:
                all_ok = False
            print(f"  {label:20s} [{status:7s}] {path}")
        return 0 if all_ok else 1

    return 0


def cli_entry() -> None:
    """Entry point for the unified 'synaptica' console_script."""
    sys.exit(main())


if __name__ == "__main__":
    cli_entry()
