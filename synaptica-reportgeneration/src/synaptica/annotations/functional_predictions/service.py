"""Functional impact predictions annotation service.

Aggregates GOF/LOF predictions from three independent sources:
Bosselman MLT, MissION, and curated literature studies.
"""

from synaptica.annotations.functional_predictions.bosselman import load_bosselman_predictions
from synaptica.annotations.functional_predictions.literature import load_literature_annotations
from synaptica.annotations.functional_predictions.mission import load_mission_predictions
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.functional_predictions")


class FunctionalPredictionsService:
    """Annotation module for functional impact predictions."""

    name = "functional_impact"

    def __init__(self, config: dict):
        self.config = config
        self._bosselman = load_bosselman_predictions(config["func_file_bosselman"])
        self._mission = load_mission_predictions(config["func_file_mission"])
        self._literature = load_literature_annotations(config["func_file_literature"])

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return functional impact predictions from all three sources."""
        # Bosselman lookup
        #boss_key = (gene, position, ref_aa, alt_aa)
        #boss = self._bosselman.get(boss_key, {})
        boss_key = f"{gene.upper()}_{ref_aa.upper()}_{position}_{alt_aa.upper()}"
        boss = self._bosselman.get(boss_key, {})
        logger.debug(f"Bosselmann key: {boss_key}")
        logger.debug(f'Bosselmann: {boss}')

        # MissION lookup (uses aa_change format like "R582C")
        #aa_change = f"{ref_aa}{position}{alt_aa}"
        #mission = self._mission.get((gene, aa_change), {})
        mission_key = f"{gene.upper()}_{ref_aa.upper()}_{position}_{alt_aa.upper()}"
        logger.debug(f"MissION key: {mission_key}")
        mission = self._mission.get(mission_key, {})
        logger.debug(f"MissION: {mission}")

        # Literature lookup
        lit_key = (gene, position, ref_aa, alt_aa)
        lit = self._literature.get(lit_key, {})

        return {
            "bosselmann": {
                'score': boss,
            },
            "mission": {
                "gof_probability": mission,
            },
            "literature": {
                "net_change": lit.get("net_change", ""),
                "pmids": lit.get("pmids", []),
            },
        }
