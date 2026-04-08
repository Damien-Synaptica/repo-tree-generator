"""ClinVar SQLite database builder.

Builds and manages the Synaptica.db SQLite database from parsed
ClinVar XML data, containing only variants for genes in the panel.
"""

from pathlib import Path

from synaptica.persistence.sqlite import execute_many, execute_query, get_connection
from synaptica.utils.logging import get_logger

logger = get_logger("annotations.clinvar.database")


def build_database(db_path: str, variants: list[dict], accessions: list[dict]) -> None:
    """Create the Synaptica.db ClinVar database from parsed data.

    Args:
        db_path: Path to Synaptica.db.
        variants: List of variant dicts from the parser.
        accessions: List of accession dicts from the parser.
    """
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with get_connection(path) as conn:
        conn.execute("DROP TABLE IF EXISTS Variants")
        conn.execute("DROP TABLE IF EXISTS ClinVarAccessions")

        conn.execute("""
            CREATE TABLE Variants (
                variation_id TEXT,
                gene TEXT,
                name TEXT,
                protein_change TEXT,
                position INTEGER,
                ref_aa TEXT,
                alt_aa TEXT,
                clinical_significance TEXT,
                review_status TEXT,
                last_evaluated TEXT,
                variation_type TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE ClinVarAccessions (
                variation_id TEXT,
                accession TEXT,
                clinical_significance TEXT,
                review_status TEXT,
                submitter TEXT,
                submission_date TEXT
            )
        """)

        # Insert variants
        conn.executemany(
            """INSERT INTO Variants VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                (
                    v["variation_id"], v["gene"], v["name"],
                    v["protein_change"], v["position"],
                    v["ref_aa"], v["alt_aa"],
                    v["clinical_significance"], v["review_status"],
                    v["last_evaluated"], v["variation_type"],
                )
                for v in variants
            ],
        )

        # Insert accessions
        conn.executemany(
            """INSERT INTO ClinVarAccessions VALUES (?, ?, ?, ?, ?, ?)""",
            [
                (
                    a["variation_id"], a["accession"],
                    a["clinical_significance"], a["review_status"],
                    a["submitter"], a["submission_date"],
                )
                for a in accessions
            ],
        )

        # Create indexes
        conn.execute("CREATE INDEX idx_variants_gene ON Variants(gene)")
        conn.execute("CREATE INDEX idx_variants_gene_pos ON Variants(gene, position)")
        conn.execute("CREATE INDEX idx_accessions_vid ON ClinVarAccessions(variation_id)")

        conn.commit()

    logger.info(
        "Built ClinVar database: %d variants, %d accessions at %s",
        len(variants), len(accessions), path,
    )


def query_variants_by_gene(db_path: str, gene: str) -> list[dict]:
    """Get all ClinVar variants for a gene."""
    return execute_query(
        db_path,
        "SELECT * FROM Variants WHERE gene = ?",
        (gene,),
    )


def query_variants_at_position(db_path: str, gene: str, position: int) -> list[dict]:
    """Get ClinVar variants at a specific position."""
    return execute_query(
        db_path,
        "SELECT * FROM Variants WHERE gene = ? AND position = ?",
        (gene, position),
    )
