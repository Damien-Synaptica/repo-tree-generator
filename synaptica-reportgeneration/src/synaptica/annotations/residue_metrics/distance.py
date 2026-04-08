#import pard
from Bio.Align import substitution_matrices
from synaptica.annotations.residue_metrics.matrices import distance

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.residue_metrics.distance")

# Load the official matrix once
_MATRIX = substitution_matrices.load("BLOSUM62")


def compute_distances(ref_aa: str, alt_aa: str) -> dict:
    ref = ref_aa.upper()
    alt = alt_aa.upper()

    results = {
        "blosum62": None,
        "grantham": None,
        "miyata": None,
        "sneath": None,
    }

    try:
        # Cast to int to satisfy the type checker and avoid NumPy conflicts
        results["blosum62"] = int(_MATRIX[ref][alt])
    except (KeyError, TypeError, ValueError):
        results["blosum62"] = None

    # 2. Get the others from pard
    try:
        results['grantham'] = int(distance(ref, alt, 'grantham'))
    except Exception:
        results["grantham"] = None

    try:
        results["miyata"] = int(distance(ref, alt, 'miyata'))
    except Exception:
        results["miyata"] = None

    try:
        results['sneath'] = int(distance(ref, alt, 'sneath_pc1'))
    except Exception:
        results["sneath"] = None

    logger.debug(f"compute_distance: {results}")
    return results
