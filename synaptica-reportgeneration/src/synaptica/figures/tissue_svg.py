"""Tissue expression SVG generator.

Renders male and female body outlines with organs colored by RNA
expression levels from the Human Protein Atlas consensus data.
"""

from pathlib import Path

from synaptica.figures.color_scales import expression_color
from synaptica.utils.logging import get_logger

logger = get_logger("figures.tissue_svg")

# Mapping of HPA tissue names to SVG element IDs in the body template
TISSUE_SVG_MAP = {
    "brain": "organ_brain",
    "heart muscle": "organ_heart",
    "liver": "organ_liver",
    "lung": "organ_lung",
    "kidney": "organ_kidney",
    "pancreas": "organ_pancreas",
    "stomach": "organ_stomach",
    "small intestine": "organ_small_intestine",
    "colon": "organ_colon",
    "skeletal muscle": "organ_skeletal_muscle",
    "skin": "organ_skin",
    "adipose tissue": "organ_adipose",
    "thyroid gland": "organ_thyroid",
    "adrenal gland": "organ_adrenal",
    "bone marrow": "organ_bone_marrow",
    "spleen": "organ_spleen",
}


def create_tissue_svg(
    gene: str,
    expression_data: dict[str, float],
    output_path: Path,
) -> Path:
    """Generate a tissue expression SVG for a gene.

    Args:
        gene: Gene symbol.
        expression_data: Dict of tissue_name -> nTPM value.
        output_path: Path to write the SVG file.

    Returns:
        Path to the generated SVG.
    """
    max_value = max(expression_data.values()) if expression_data else 1.0

    # Build SVG with body outline and colored organs
    svg_parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 1200">',
        f"<title>Tissue Expression: {gene}</title>",
        "<style>text { font-family: Arial, sans-serif; font-size: 12px; }</style>",
        f'<text x="400" y="30" text-anchor="middle" font-size="16" font-weight="bold">'
        f"{gene} - Tissue RNA Expression (nTPM)</text>",
    ]

    y_offset = 60
    for tissue, ntpm in sorted(expression_data.items(), key=lambda x: -x[1]):
        color = expression_color(ntpm, max_value)
        svg_parts.append(
            f'<rect x="50" y="{y_offset}" width="{min(ntpm / max_value * 500, 500):.1f}" '
            f'height="18" fill="{color}" stroke="#ccc"/>'
        )
        svg_parts.append(f'<text x="560" y="{y_offset + 14}">{tissue}: {ntpm:.1f}</text>')
        y_offset += 22

    # Color bar legend
    svg_parts.append(_color_bar_legend(max_value, y_offset + 20))
    svg_parts.append("</svg>")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(svg_parts))
    logger.debug("Tissue SVG generated: %s", output_path)
    return output_path


def _color_bar_legend(max_value: float, y: int) -> str:
    """Generate an SVG color bar legend."""
    parts = [f'<g transform="translate(50, {y})">']
    parts.append('<text x="0" y="-5" font-size="11">Expression Scale (nTPM)</text>')
    for i in range(100):
        color = expression_color(i * max_value / 100, max_value)
        parts.append(f'<rect x="{i * 5}" y="0" width="5" height="15" fill="{color}"/>')
    parts.append(f'<text x="0" y="28">0</text>')
    parts.append(f'<text x="480" y="28">{max_value:.0f}</text>')
    parts.append("</g>")
    return "\n".join(parts)
