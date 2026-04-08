"""CLI handler for the batch processing command."""

import argparse

from synaptica.core.batch import batch_master
from synaptica.core.pipeline import PipelineContext
from synaptica.utils.logging import get_logger

logger = get_logger("cli.batch")


def run_batch(args: argparse.Namespace) -> int:
    """Execute batch processing with the given CLI arguments."""
    try:
        ctx = PipelineContext()
        ctx.initialize()

        logger.info(
            "Starting batch: run_type=%s, test=%s, jump_to=%s, resume=%s",
            args.run_type,
            args.test,
            args.jump_to,
            args.resume,
        )

        batch_master(
            ctx,
            run_type=args.run_type,
            test=args.test,
            test_number=args.test_number,
            jump_to=args.jump_to,
            resume=args.resume,
        )
        return 0

    except KeyboardInterrupt:
        logger.info("Batch interrupted by user")
        return 130
    except Exception:
        logger.exception("Batch processing failed")
        return 1


def main() -> None:
    """Standalone entry point for synaptica-batch."""
    import sys

    from synaptica.cli.main import build_parser

    parser = build_parser()
    args = parser.parse_args(["batch"] + sys.argv[1:])
    sys.exit(run_batch(args))
