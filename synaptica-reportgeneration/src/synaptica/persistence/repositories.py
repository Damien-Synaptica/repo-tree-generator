"""Repository pattern for ClinVar and Citations database access."""

from pathlib import Path

from synaptica.persistence.sqlite import execute_many, execute_query
from synaptica.utils.logging import get_logger

logger = get_logger("repositories")


class ClinVarRepository:
    """Access layer for the ClinVar Synaptica.db SQLite database."""

    def __init__(self, clinvar_path: str):
        self.db_path = Path(clinvar_path) / "Synaptica.db"

    def get_variants_by_gene(self, gene: str) -> list[dict]:
        """Get all ClinVar variants for a gene."""
        return execute_query(
            self.db_path,
            "SELECT * FROM Variants WHERE gene = ?",
            (gene,),
        )

    def get_variants_at_position(self, gene: str, position: int) -> list[dict]:
        """Get ClinVar variants at a specific position."""
        return execute_query(
            self.db_path,
            "SELECT * FROM Variants WHERE gene = ? AND position = ?",
            (gene, position),
        )

    def get_variants_at_positions(self, gene: str, positions: list[int]) -> list[dict]:
        """Get ClinVar variants at multiple positions."""
        placeholders = ",".join("?" * len(positions))
        return execute_query(
            self.db_path,
            f"SELECT * FROM Variants WHERE gene = ? AND position IN ({placeholders})",
            (gene, *positions),
        )

    def get_accessions(self, variation_id: str) -> list[dict]:
        """Get SCV accessions for a ClinVar variation."""
        return execute_query(
            self.db_path,
            "SELECT * FROM ClinVarAccessions WHERE variation_id = ?",
            (variation_id,),
        )


class CitationsRepository:
    """Access layer for the PubMed citations.db SQLite database."""

    def __init__(self, citations_db: str):
        self.db_path = citations_db

    def get_citation(self, pmid: str) -> dict | None:
        """Get citation metadata for a PubMed ID."""
        rows = execute_query(
            self.db_path,
            "SELECT * FROM citations WHERE pubmed_id = ?",
            (pmid,),
        )
        return rows[0] if rows else None

    def citation_exists(self, pmid: str) -> bool:
        """Check if a citation is already in the database."""
        rows = execute_query(
            self.db_path,
            "SELECT 1 FROM citations WHERE pubmed_id = ? LIMIT 1",
            (pmid,),
        )
        return len(rows) > 0

    def insert_citations(self, citations: list[tuple]) -> int:
        """Batch insert citation records.

        Each tuple: (pubmed_id, title, authors, journal, year, volume, pages, abstract, doi)
        """
        return execute_many(
            self.db_path,
            """INSERT OR IGNORE INTO citations
               (pubmed_id, title, authors, journal, year, volume, pages, abstract, doi)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            citations,
        )

    def get_all_pmids(self) -> list[str]:
        """Return all PubMed IDs in the database."""
        rows = execute_query(self.db_path, "SELECT pubmed_id FROM citations")
        return [r["pubmed_id"] for r in rows]
