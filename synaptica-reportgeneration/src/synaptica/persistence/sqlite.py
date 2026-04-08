"""SQLite database utilities for ClinVar and citations databases."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from synaptica.utils.exceptions import DatabaseError
from synaptica.utils.logging import get_logger

logger = get_logger("sqlite")


@contextmanager
def get_connection(db_path: str | Path):
    """Context manager for SQLite connections with WAL mode."""
    conn = None
    try:
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        yield conn
    except sqlite3.Error as e:
        raise DatabaseError(f"SQLite error on {db_path}: {e}") from e
    finally:
        if conn:
            conn.close()


def execute_query(db_path: str | Path, query: str, params: tuple = ()) -> list[dict]:
    """Execute a SELECT query and return results as a list of dicts."""
    with get_connection(db_path) as conn:
        cursor = conn.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def execute_many(db_path: str | Path, query: str, data: list[tuple]) -> int:
    """Execute an INSERT/UPDATE for multiple rows. Returns rows affected."""
    with get_connection(db_path) as conn:
        cursor = conn.executemany(query, data)
        conn.commit()
        return cursor.rowcount


def table_exists(db_path: str | Path, table_name: str) -> bool:
    """Check if a table exists in the database."""
    rows = execute_query(
        db_path,
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,),
    )
    return len(rows) > 0


def create_tables_from_schema(db_path: str | Path, schema_path: str | Path) -> None:
    """Execute a SQL schema file to create tables."""
    schema = Path(schema_path).read_text()
    with get_connection(db_path) as conn:
        conn.executescript(schema)
        logger.info("Created tables in %s from %s", db_path, schema_path)
