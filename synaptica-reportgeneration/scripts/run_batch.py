#!/usr/bin/env python3
"""Batch processing script - processes all genes in the gene list."""

import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from synaptica.core.batch import batch_master
from synaptica.core.pipeline import PipelineContext
from synaptica.utils.logging import setup_logging, get_logger

setup_logging()
logger = get_logger("run_batch")


def main():
    parser = argparse.ArgumentParser(description="Run batch processing for all genes")
    parser.add_argument(
        "--run-type",
        dest="run_type",
        default="SNV",
        choices=["SNV", "DNV", "TNV"],
        help="Type of variants to process (default: SNV)",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Enable test mode with limited genes",
    )
    parser.add_argument(
        "--test-number",
        dest="test_number",
        type=int,
        default=10,
        help="Number of genes for test mode (default: 10)",
    )
    parser.add_argument(
        "--jump-to",
        dest="jump_to",
        type=str,
        default=None,
        help="Skip to a specific gene by name",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume from checkpoint",
    )
    parser.add_argument(
        "--batch-run",
        dest="batch_run",
        action="store_true",
        help="Enable batch run mode",
    )

    args = parser.parse_args()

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
        logger.info("Batch processing complete")
        return 0

    except KeyboardInterrupt:
        logger.info("Batch interrupted by user")
        return 130
    except Exception:
        logger.exception("Batch processing failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
