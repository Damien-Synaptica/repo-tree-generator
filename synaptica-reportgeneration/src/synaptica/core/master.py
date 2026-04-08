"""Master orchestrator -- the core annotation function.

Calls every annotation module for a single variant and assembles
the final annotations.json structure.
"""

from synaptica.core.json_builder import build_annotation_json
from synaptica.core.pipeline import PipelineContext
from synaptica.domain.identifiers import VariantId
from synaptica.utils.file_io import annotation_path, ensure_dir, variant_dir, write_json
from synaptica.utils.logging import get_logger

logger = get_logger("master")


def annotate_variant(
    ctx: PipelineContext,
    gene: str,
    ref_aa: str,
    position: int,
    alt_aa: str,
) -> dict:
    """Run all annotation modules for a single variant and return the result dict.

    This is the core function that the batch runner and single-variant
    CLI both call. It iterates over every registered annotation module,
    collects results, and merges them into the output schema.

    Args:
        ctx: Pipeline context with config and module registry.
        gene: HGNC gene symbol.
        ref_aa: Reference amino acid (single letter).
        position: Protein position (1-based).
        alt_aa: Alternate amino acid (single letter).

    Returns:
        The assembled annotation dictionary matching the JSON schema.
    """
    vid = VariantId(gene=gene, ref_aa=ref_aa, position=position, alt_aa=alt_aa)
    logger.debug("Annotating variant: %s", vid.label)

    raw_results = {}

    for module in ctx.registry.all_modules():
        try:
            data = module.annotate(gene, ref_aa, position, alt_aa)
            raw_results[module.name] = data
        except Exception:
            logger.exception("Module '%s' failed for variant %s", module.name, vid.label)
            raw_results[module.name] = {"error": f"Module {module.name} failed"}

    with open('./test_results.json', 'w') as f:
        import json
        json.dump(raw_results, f)

    return build_annotation_json(raw_results)


def annotate_and_save(
    ctx: PipelineContext,
    gene: str,
    ref_aa: str,
    position: int,
    alt_aa: str,
    skip_existing: bool = True,
) -> dict | None:
    """Annotate a variant and write annotations.json to disk.

    Args:
        ctx: Pipeline context.
        gene, ref_aa, position, alt_aa: Variant identifiers.
        skip_existing: If True, skip variants that already have an annotations.json.

    Returns:
        The annotation dict, or None if skipped.
    """
    output_path = annotation_path(str(ctx.synaptica_path), gene, ref_aa, position, alt_aa)

    if skip_existing and output_path.exists():
        logger.debug("Skipping existing: %s", output_path)
        return None

    result = annotate_variant(ctx, gene, ref_aa, position, alt_aa)

    vdir = variant_dir(str(ctx.synaptica_path), gene, ref_aa, position, alt_aa)
    ensure_dir(vdir)
    ensure_dir(vdir / "figures")
    write_json(result, output_path)

    logger.debug("Saved: %s", output_path)
    return result
