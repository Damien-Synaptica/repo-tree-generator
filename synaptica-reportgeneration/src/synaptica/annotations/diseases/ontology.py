"""Human Disease Ontology (DO) parser and depth calculator.

Parses HumanDO.obo to build a hierarchy tree and compute term depths
for filtering out overly broad disease terms.
"""

from pathlib import Path

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.diseases.ontology")


class DiseaseOntology:
    """Parsed Disease Ontology hierarchy with depth calculation."""

    def __init__(self):
        self._parents: dict[str, list[str]] = {}
        self._names: dict[str, str] = {}
        self._depth_cache: dict[str, int] = {}

    def parse_obo(self, obo_path: str) -> None:
        """Parse a HumanDO.obo file.

        Args:
            obo_path: Path to HumanDO.obo.
        """
        path = Path(obo_path)
        if not path.exists():
            logger.warning("Disease Ontology OBO not found: %s", path)
            return

        current_id = ""
        current_name = ""
        current_parents: list[str] = []
        in_term = False

        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line == "[Term]":
                    if current_id:
                        self._names[current_id] = current_name
                        self._parents[current_id] = current_parents
                    current_id = ""
                    current_name = ""
                    current_parents = []
                    in_term = True
                elif line == "" and in_term:
                    if current_id:
                        self._names[current_id] = current_name
                        self._parents[current_id] = current_parents
                    current_id = ""
                    current_name = ""
                    current_parents = []
                    in_term = False
                elif in_term:
                    if line.startswith("id: "):
                        current_id = line[4:].strip()
                    elif line.startswith("name: "):
                        current_name = line[6:].strip()
                    elif line.startswith("is_a: "):
                        parent_id = line[6:].split("!")[0].strip()
                        current_parents.append(parent_id)

        # Save last term
        if current_id:
            self._names[current_id] = current_name
            self._parents[current_id] = current_parents

        logger.info("Parsed Disease Ontology: %d terms", len(self._names))

    def get_depth(self, doid: str) -> int:
        """Compute the depth of a DO term in the hierarchy.

        Depth 0 = root terms with no parents.
        Uses BFS to find minimum depth (shortest path to root).

        Args:
            doid: Disease Ontology ID (e.g. DOID:4).

        Returns:
            Depth in the hierarchy.
        """
        if doid in self._depth_cache:
            return self._depth_cache[doid]

        if doid not in self._parents:
            return 0

        # BFS to find shortest path to a root
        visited = {doid}
        queue = [(doid, 0)]
        min_depth = 0

        while queue:
            current, depth = queue.pop(0)
            parents = self._parents.get(current, [])
            if not parents:
                min_depth = depth
                break
            for parent in parents:
                if parent not in visited:
                    visited.add(parent)
                    queue.append((parent, depth + 1))

        self._depth_cache[doid] = min_depth
        return min_depth

    def get_name(self, doid: str) -> str:
        """Get the human-readable name of a DO term."""
        return self._names.get(doid, "")

    @property
    def size(self) -> int:
        return len(self._names)
