"""Report generation service -- coordinates annotation output with PDF rendering."""

from pathlib import Path

from synaptica.utils.file_io import annotation_path, read_json
from synaptica.utils.logging import get_logger

logger = get_logger("service.report")


def load_annotation(synaptica_path: str, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
    """Load a variant's annotations.json from disk."""
    path = annotation_path(synaptica_path, gene, ref_aa, position, alt_aa)
    return read_json(path)


def get_figures_dir(synaptica_path: str, gene: str, ref_aa: str, position: int, alt_aa: str) -> Path:
    """Return the path to the variant's figures directory."""
    from synaptica.utils.file_io import variant_dir
    return variant_dir(synaptica_path, gene, ref_aa, position, alt_aa) / "figures"


def list_generated_figures(synaptica_path: str, gene: str, ref_aa: str, position: int, alt_aa: str) -> list[Path]:
    """List all SVG figures generated for a variant."""
    figs_dir = get_figures_dir(synaptica_path, gene, ref_aa, position, alt_aa)
    if not figs_dir.exists():
        return []
    return sorted(figs_dir.glob("*.svg"))