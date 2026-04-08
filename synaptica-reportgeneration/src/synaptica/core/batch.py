"""Batch runner -- processes all variants across all genes.

Reads the gene list and All_SNVs_All_Genes.csv, iterates over
every variant, and calls the master annotator with checkpoint support.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from synaptica.core.checkpoint import load_checkpoint, save_checkpoint
from synaptica.core.master import annotate_and_save
from synaptica.core.pipeline import PipelineContext
from synaptica.utils.file_io import read_csv, read_gene_list
from synaptica.utils.logging import get_logger

logger = get_logger("batch")

BATCH_WORKERS = 20


def batch_master(
    ctx: PipelineContext,
    run_type: str = "SNV",
    test: bool = False,
    test_number: int = 10,
    jump_to: str | None = None,
    resume: bool = False,
) -> None:
    """Process all variants across all genes.

    Args:
        ctx: Initialized pipeline context.
        run_type: Variant type (SNV, DNV, TNV).
        test: If True, limit variants per gene for testing.
        test_number: Number of variants to process in test mode.
        jump_to: Skip to this gene symbol.
        resume: If True, resume from last checkpoint.
    """
    gene_list = read_gene_list(ctx.gene_list_path)
    genes = gene_list["gene"].tolist()

    # Load all SNVs
    all_snvs_path = ctx.synaptica_path / "All_SNVs_All_Genes.csv"
    all_snvs = read_csv(all_snvs_path)

    # Resume from checkpoint
    start_gene = None
    start_index = 0
    if resume:
        checkpoint = load_checkpoint(ctx.synaptica_path)
        if checkpoint:
            start_gene = checkpoint["last_completed_gene"]
            start_index = checkpoint["last_completed_variant_index"] + 1
            logger.info("Resuming from gene=%s, index=%d", start_gene, start_index)

    # Jump to specific gene
    if jump_to:
        start_gene = jump_to
        start_index = 0
        logger.info("Jumping to gene: %s", jump_to)

    # Find starting position in gene list
    skipping = start_gene is not None
    total_processed = 0
    total_skipped = 0

    for gene in genes:
        if skipping:
            if gene == start_gene:
                skipping = False
            else:
                continue

        # Filter SNVs for this gene
        gene_snvs = all_snvs[all_snvs["gene"] == gene]

        if test:
            gene_snvs = gene_snvs.head(test_number)

        variants = gene_snvs.to_dict("records")
        logger.info("Processing gene %s: %d variants", gene, len(variants))

        def process_variant(row):
            result = annotate_and_save(
                ctx,
                gene=row["gene"],
                ref_aa=row["original_aa"],
                position=int(row["position"]),
                alt_aa=row["substituted_aa"],
                skip_existing=True,
            )
            return 1 if result is not None else 0

        processed = 0
        skipped = 0

        with ThreadPoolExecutor(max_workers=BATCH_WORKERS) as executor:
            futures = []
            for i, row in enumerate(variants):
                if gene == start_gene and i < start_index:
                    skipped += 1
                    continue
                futures.append(executor.submit(process_variant, row))

            for future in tqdm(as_completed(futures), total=len(futures), desc=gene):
                try:
                    result = future.result()
                    if result:
                        processed += 1
                    else:
                        skipped += 1
                except Exception:
                    skipped += 1

        total_processed += processed
        total_skipped += skipped

        # Save checkpoint after each gene
        save_checkpoint(ctx.synaptica_path, gene=gene, variant_index=len(variants) - 1)
        start_index = 0  # Reset for subsequent genes

    logger.info(
        "Batch complete: %d processed, %d skipped",
        total_processed,
        total_skipped,
    )
