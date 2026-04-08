#!/usr/bin/env python3
"""Variant annotation script - annotate a single variant."""

import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from synaptica.core.pipeline import PipelineContext
from synaptica.utils.logging import setup_logging, get_logger

setup_logging()
logger = get_logger("run_variant")


def main():
    parser = argparse.ArgumentParser(description="Annotate a single variant")
    parser.add_argument(
        "--gene-name",
        required=True,
        help="Gene name (e.g., SCN1A)",
    )
    parser.add_argument(
        "--original-aa",
        required=True,
        dest="original_aa",
        help="Original amino acid (single letter)",
    )
    parser.add_argument(
        "--position",
        type=int,
        required=True,
        help="Amino acid position",
    )
    parser.add_argument(
        "--substituted-aa",
        required=True,
        dest="substituted_aa",
        help="Substituted amino acid (single letter)",
    )

    args = parser.parse_args()

    try:
        ctx = PipelineContext()
        ctx.initialize()

        from synaptica.services.variant_service import VariantService

        service = VariantService(ctx)
        result = service.annotate_variant(
            gene_name=args.gene_name,
            original_aa=args.original_aa,
            position=args.position,
            substituted_aa=args.substituted_aa,
        )

        import json

        print(json.dumps(result, indent=2))
        return 0

    except Exception:
        logger.exception("Variant annotation failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
