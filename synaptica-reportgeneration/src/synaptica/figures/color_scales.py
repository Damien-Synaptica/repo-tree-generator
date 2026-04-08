"""Color scales for SVG figure generation.

Provides color mapping functions for expression levels used in
tissue, brain, and subcellular SVG visualizations.
"""


def expression_color(value: float, max_value: float) -> str:
    """Map an expression value to a white-yellow-orange-red color scale.

    Args:
        value: Expression level (nTPM or similar).
        max_value: Maximum value for normalization.

    Returns:
        Hex color string (e.g. "#FF6600").
    """
    if max_value <= 0 or value <= 0:
        return "#FFFFFF"

    ratio = min(value / max_value, 1.0)

    if ratio < 0.33:
        # White to yellow
        t = ratio / 0.33
        r = 255
        g = 255
        b = int(255 * (1 - t))
    elif ratio < 0.66:
        # Yellow to orange
        t = (ratio - 0.33) / 0.33
        r = 255
        g = int(255 - 155 * t)
        b = 0
    else:
        # Orange to red
        t = (ratio - 0.66) / 0.34
        r = 255
        g = int(100 - 100 * t)
        b = 0

    return f"#{r:02X}{g:02X}{b:02X}"


def dot_size(fraction: float, min_radius: float = 2.0, max_radius: float = 10.0) -> float:
    """Map a fraction (0-1) to a dot radius for dot matrix plots.

    Args:
        fraction: Fraction of cells expressing the gene (0 to 1).
        min_radius: Minimum dot radius in SVG units.
        max_radius: Maximum dot radius in SVG units.
    """
    return min_radius + fraction * (max_radius - min_radius)
