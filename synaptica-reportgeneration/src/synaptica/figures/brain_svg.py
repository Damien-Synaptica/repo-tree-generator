"""Brain expression SVG generator.

Generates bar plots and dot matrix visualizations of brain region
and cell-type expression from Siletti et al. single-nuclei RNA-seq data.
"""

from pathlib import Path

from synaptica.figures.color_scales import dot_size, expression_color
from synaptica.utils.logging import get_logger

logger = get_logger("figures.brain_svg")


def create_brain_svg(
    gene: str,
    region_data: dict[str, float],
    cell_type_data: dict[str, dict] | None = None,
    output_path: Path | None = None,
) -> Path:
    """Generate a brain expression SVG with bar plot and optional dot matrix.

    Args:
        gene: Gene symbol.
        region_data: Dict of brain_region -> expression_value.
        cell_type_data: Optional dict of cell_type -> {mean_expr, fraction}.
        output_path: Path to write the SVG file.

    Returns:
        Path to the generated SVG.
    """
    max_expr = max(region_data.values()) if region_data else 1.0
    bar_height = 20
    bar_gap = 5
    n_regions = len(region_data)
    svg_height = 80 + n_regions * (bar_height + bar_gap)

    if cell_type_data:
        svg_height += 50 + len(cell_type_data) * 25

    svg_parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {svg_height}">',
        "<style>text { font-family: Arial, sans-serif; font-size: 11px; }</style>",
        f'<text x="450" y="25" text-anchor="middle" font-size="14" font-weight="bold">'
        f"{gene} - Brain Expression (Single-Nuclei RNA-seq)</text>",
    ]

    # Bar plot for brain regions
    y = 50
    for region, expr in sorted(region_data.items(), key=lambda x: -x[1]):
        bar_width = (expr / max_expr) * 400 if max_expr > 0 else 0
        color = expression_color(expr, max_expr)
        svg_parts.append(f'<text x="195" y="{y + 14}" text-anchor="end">{region}</text>')
        svg_parts.append(
            f'<rect x="200" y="{y}" width="{bar_width:.1f}" height="{bar_height}" fill="{color}" stroke="#999"/>'
        )
        svg_parts.append(f'<text x="{205 + bar_width:.0f}" y="{y + 14}">{expr:.2f}</text>')
        y += bar_height + bar_gap

    # Dot matrix for cell types
    if cell_type_data:
        y += 20
        svg_parts.append(
            f'<text x="450" y="{y}" text-anchor="middle" font-size="12" font-weight="bold">Cell-Type Expression</text>'
        )
        y += 20
        for ct, vals in sorted(cell_type_data.items()):
            mean_expr = vals.get("mean_expr", 0)
            fraction = vals.get("fraction", 0)
            radius = dot_size(fraction)
            color = expression_color(mean_expr, max_expr)
            svg_parts.append(f'<text x="195" y="{y + 5}" text-anchor="end">{ct}</text>')
            svg_parts.append(f'<circle cx="220" cy="{y}" r="{radius:.1f}" fill="{color}" stroke="#666"/>')
            y += 25

    svg_parts.append("</svg>")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(svg_parts))
    logger.debug("Brain SVG generated: %s", output_path)
    return output_path
