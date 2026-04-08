"""Structural neighbor discovery using amino acid networks.

Uses pre-computed amino acid network (AAN) graphs from AlphaFold2
structures to find spatially proximate residues.
"""

import pickle
from pathlib import Path

from synaptica.caching.memory_cache import MemoryCache
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.related_variants.structural")


def load_aan_graphs(aan_directory: str, gene_list: list[str]) -> MemoryCache:
    """Load pre-computed amino acid network pickle files.

    Each AAN pickle contains a graph where nodes are residues and
    edges represent spatial proximity (< 5 angstroms C-alpha distance).

    Args:
        aan_directory: Directory containing {GENE}_AAN.pickle files.
        gene_list: List of gene symbols to load.

    Returns:
        MemoryCache keyed by gene -> networkx Graph.
    """
    cache = MemoryCache("aan_graphs")
    base = Path(aan_directory)

    for gene in gene_list:
        pickle_path = base / f"{gene}_AAN.pickle"
        if pickle_path.exists():
            try:
                with open(pickle_path, "rb") as f:
                    graph = pickle.load(f)
                cache.put(gene, graph)
            except Exception:
                logger.warning("Failed to load AAN for %s", gene)

    logger.info("Loaded %d AAN graphs", cache.size)
    return cache


def find_structural_neighbors(
    aan_cache: MemoryCache,
    gene: str,
    position: int,
) -> list[int]:
    """Find structurally adjacent residue positions.

    Given a query position, finds all residues that are spatially
    proximate in the 3D protein structure via the AAN graph.

    Args:
        aan_cache: Pre-loaded AAN graph cache.
        gene: Gene symbol.
        position: Query protein position (1-based).

    Returns:
        List of neighbor positions.
    """
    graph = aan_cache.get(gene)
    if graph is None:
        return []

    # Find the node for this position
    target_node = None
    for node in graph.nodes():
        node_pos = _get_node_position(node, graph)
        if node_pos == position:
            target_node = node
            break

    if target_node is None:
        return []

    # Get all neighbors
    neighbors = []
    for neighbor in graph.neighbors(target_node):
        neighbor_pos = _get_node_position(neighbor, graph)
        if neighbor_pos is not None and neighbor_pos != position:
            neighbors.append(neighbor_pos)

    return sorted(set(neighbors))


def _get_node_position(node, graph) -> int | None:
    """Extract the residue position from an AAN graph node.

    Node format varies by biographs version -- try common patterns.
    """
    # Try as integer directly
    if isinstance(node, int):
        return node

    # Try node attribute
    node_data = graph.nodes.get(node, {})
    pos = node_data.get("position", node_data.get("resid", None))
    if pos is not None:
        return int(pos)

    # Try parsing from string (e.g., "ALA42")
    if isinstance(node, str):
        import re

        match = re.search(r"(\d+)", str(node))
        if match:
            return int(match.group(1))

    return None
