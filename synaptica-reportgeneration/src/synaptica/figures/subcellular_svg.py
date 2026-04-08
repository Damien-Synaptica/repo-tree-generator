"""Subcellular localization SVG generator.

Modifies the SwissBioPics Animal Cell SVG template to highlight
compartments where a gene's protein product is localized.
"""

from pathlib import Path

from synaptica.utils.logging import get_logger

logger = get_logger("figures.subcellular_svg")

HIGHLIGHT_COLOR = "#FF6B6B"
HIGHLIGHT_OPACITY = "0.6"


def create_subcellular_svg(
    gene: str,
    locations: list[str],
    location_to_svg_id: dict[str, str],
    base_svg_path: Path,
    output_path: Path,
) -> Path:
    """Generate a subcellular localization SVG by highlighting compartments.

    Args:
        gene: Gene symbol.
        locations: List of UniProt subcellular location terms.
        location_to_svg_id: Mapping from UniProt terms to SwissBioPics element IDs.
        base_svg_path: Path to the Animal_cells.svg template.
        output_path: Path to write the modified SVG.

    Returns:
        Path to the generated SVG.
    """
    svg_content = base_svg_path.read_text()

    highlighted = 0
    for location in locations:
        svg_id = location_to_svg_id.get(location)
        if svg_id and svg_id in svg_content:
            # Add fill color to the matching SVG element
            svg_content = svg_content.replace(
                f'id="{svg_id}"',
                f'id="{svg_id}" fill="{HIGHLIGHT_COLOR}" fill-opacity="{HIGHLIGHT_OPACITY}"',
            )
            highlighted += 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg_content)
    logger.debug(
        "Subcellular SVG: %s - %d/%d locations highlighted",
        gene,
        highlighted,
        len(locations),
    )
    return output_path
