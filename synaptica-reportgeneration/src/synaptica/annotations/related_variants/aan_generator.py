"""Amino Acid Network (AAN) generator from AlphaFold structures.

Generates network graphs where nodes are residues and edges connect
spatially proximate residues (< threshold distance).
"""

import pickle
from pathlib import Path
from typing import Optional

import numpy as np

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.related_variants.aan_generator")

DISTANCE_THRESHOLD_ANGSTROM = 5.0


def load_pdb_alphafold(uniprot_id: str, pdb_dir: Path) -> Optional[np.ndarray]:
    """Load CA coordinates from AlphaFold PDB file.

    Args:
        uniprot_id: UniProt ID (e.g., P35498)
        pdb_dir: Directory containing AF-*.pdb files

    Returns:
        Nx4 array of [residue_number, x, y, z] or None if not found
    """
    # Look for AF-{UniProtID}-F1-model_v4.pdb
    pdb_files = list(pdb_dir.glob(f"AF-{uniprot_id}-F1-model_v4.pdb"))

    if not pdb_files:
        logger.debug("No AlphaFold structure for %s", uniprot_id)
        return None

    coords = []
    with open(pdb_files[0]) as f:
        for line in f:
            if line.startswith("ATOM") and line[12:16].strip() == "CA":
                try:
                    resnum = int(line[22:26].strip())
                    x = float(line[30:38].strip())
                    y = float(line[38:46].strip())
                    z = float(line[46:54].strip())
                    coords.append([resnum, x, y, z])
                except (ValueError, IndexError):
                    continue

    if not coords:
        return None

    return np.array(coords)


def compute_aan(
    uniprot_id: str,
    pdb_dir: Path,
    distance_threshold: float = DISTANCE_THRESHOLD_ANGSTROM,
) -> Optional[dict]:
    """Compute Amino Acid Network from AlphaFold structure.

    Uses networkx-compatible graph structure stored as dict.

    Args:
        uniprot_id: UniProt ID
        pdb_dir: Directory with AlphaFold PDB files
        distance_threshold: Maximum CA distance for edge (Angstroms)

    Returns:
        Dict with nodes and edges, or None if PDB not found
    """
    coords = load_pdb_alphafold(uniprot_id, pdb_dir)
    if coords is None:
        return None

    nodes = {}
    edges = []

    positions = coords[:, 0].astype(int)
    xyz = coords[:, 1:]

    # Build nodes
    for i, pos in enumerate(positions):
        nodes[pos] = {"position": int(pos)}

    # Compute pairwise distances and build edges
    n = len(positions)
    for i in range(n):
        for j in range(i + 1, n):
            dist = np.linalg.norm(xyz[i] - xyz[j])
            if dist <= distance_threshold:
                edges.append((int(positions[i]), int(positions[j])))

    logger.info("AAN for %s: %d nodes, %d edges", uniprot_id, len(nodes), len(edges))

    return {
        "nodes": nodes,
        "edges": edges,
        "uniprot_id": uniprot_id,
        "threshold": distance_threshold,
    }


def build_aan_networkx(uniprot_id: str, pdb_dir: Path) -> Optional[object]:
    """Build networkx Graph from AlphaFold structure.

    Args:
        uniprot_id: UniProt ID
        pdb_dir: Directory with AlphaFold PDB files

    Returns:
        networkx Graph or None
    """
    try:
        import networkx as nx
    except ImportError:
        logger.warning("networkx not installed, AAN generation unavailable")
        return None

    aan_dict = compute_aan(uniprot_id, pdb_dir)
    if aan_dict is None:
        return None

    G = nx.Graph()

    for node_id, attrs in aan_dict["nodes"].items():
        G.add_node(node_id, **attrs)

    for src, dst in aan_dict["edges"]:
        G.add_edge(src, dst)

    return G


def generate_aan_for_genes(
    genes: list[tuple[str, str]],
    pdb_dir: Path,
    output_dir: Path,
    distance_threshold: float = DISTANCE_THRESHOLD_ANGSTROM,
) -> int:
    """Generate AAN pickle files for a list of genes.

    Args:
        genes: List of (gene_symbol, uniprot_id) tuples
        pdb_dir: Directory containing AlphaFold PDB files
        output_dir: Directory to save {GENE}_AAN.pickle files
        distance_threshold: CA distance threshold for edges

    Returns:
        Number of AAN files generated
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    for gene, uniprot_id in genes:
        output_path = output_dir / f"{gene}_AAN.pickle"

        if output_path.exists():
            logger.debug("AAN already exists for %s", gene)
            continue

        G = build_aan_networkx(uniprot_id, pdb_dir)
        if G is None:
            logger.warning("Could not generate AAN for %s (%s)", gene, uniprot_id)
            continue

        try:
            with open(output_path, "wb") as f:
                pickle.dump(G, f)
            count += 1
            logger.info("Generated AAN: %s", output_path)
        except Exception as e:
            logger.error("Failed to save AAN for %s: %s", gene, e)

    logger.info("Generated %d AAN files in %s", count, output_dir)
    return count
