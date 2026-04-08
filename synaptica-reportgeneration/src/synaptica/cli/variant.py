"""CLI handler for single variant annotation."""

import argparse
import json

from synaptica.core.master import annotate_and_save
from synaptica.core.pipeline import PipelineContext
from synaptica.utils.logging import get_logger
from synaptica.utils.validators import validate_variant_input

logger = get_logger("cli.variant")


def run_variant(args: argparse.Namespace) -> int:
    """Annotate a single variant and save the result."""
    errors = validate_variant_input(args.gene_name, args.original_aa, args.position, args.substituted_aa)
    if errors:
        for err in errors:
            logger.error(err)
        return 1

    try:
        ctx = PipelineContext()
        ctx.initialize()

        logger.info(
            "Annotating: %s %s%d%s",
            args.gene_name,
            args.original_aa,
            args.position,
            args.substituted_aa,
        )

        result = annotate_and_save(
            ctx,
            gene=args.gene_name,
            ref_aa=args.original_aa,
            position=args.position,
            alt_aa=args.substituted_aa,
            skip_existing=False,
        )

        if result:
            logger.info("Annotation complete")
            print(json.dumps(result, indent=2, ensure_ascii=False)[:2000] + "\n...")
        return 0

    except Exception:
        logger.exception("Variant annotation failed")
        return 1


def main() -> None:
    """Standalone entry point for synaptica-variant."""
    import sys

    from synaptica.cli.main import build_parser

    parser = build_parser()
    args = parser.parse_args(["variant"] + sys.argv[1:])
    sys.exit(run_variant(args))
