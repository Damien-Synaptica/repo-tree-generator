"""Checkpoint and resume system for batch processing.

Saves progress after each gene so processing can resume from the
last completed point after interruption.
"""

import json
from datetime import datetime
from pathlib import Path

from synaptica.utils.exceptions import CheckpointError
from synaptica.utils.logging import get_logger

logger = get_logger("checkpoint")

CHECKPOINT_FILE = "batch_checkpoint.json"


def save_checkpoint(
    output_dir: Path,
    gene: str,
    variant_index: int,
    extra: dict | None = None,
) -> None:
    """Save a checkpoint after completing a gene or variant batch.

    Args:
        output_dir: Directory to write the checkpoint file.
        gene: Last completed gene symbol.
        variant_index: Last completed variant index within the gene.
        extra: Optional additional metadata.
    """
    checkpoint = {
        "last_completed_gene": gene,
        "last_completed_variant_index": variant_index,
        "timestamp": datetime.now().isoformat(),
    }
    if extra:
        checkpoint.update(extra)

    path = Path(output_dir) / CHECKPOINT_FILE
    try:
        with open(path, "w") as f:
            json.dump(checkpoint, f, indent=2)
        logger.debug("Checkpoint saved: gene=%s, variant_index=%d", gene, variant_index)
    except OSError as e:
        raise CheckpointError(f"Failed to save checkpoint: {e}") from e


def load_checkpoint(output_dir: Path) -> dict | None:
    """Load a checkpoint file if it exists.

    Returns:
        Checkpoint dict with last_completed_gene and last_completed_variant_index,
        or None if no checkpoint exists.
    """
    path = Path(output_dir) / CHECKPOINT_FILE
    if not path.exists():
        return None

    try:
        with open(path) as f:
            checkpoint = json.load(f)
        logger.info(
            "Loaded checkpoint: gene=%s, variant_index=%d, timestamp=%s",
            checkpoint.get("last_completed_gene"),
            checkpoint.get("last_completed_variant_index"),
            checkpoint.get("timestamp"),
        )
        return checkpoint
    except (OSError, json.JSONDecodeError) as e:
        raise CheckpointError(f"Failed to load checkpoint: {e}") from e


def clear_checkpoint(output_dir: Path) -> None:
    """Remove the checkpoint file."""
    path = Path(output_dir) / CHECKPOINT_FILE
    if path.exists():
        path.unlink()
        logger.info("Checkpoint cleared")
