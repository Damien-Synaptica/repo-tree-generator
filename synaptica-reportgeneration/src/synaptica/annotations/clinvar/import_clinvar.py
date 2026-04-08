#!/usr/bin/env python3
"""Import ClinVar variant_summary.txt.gz into Synaptica.db SQLite database."""

import gzip
import re
import sqlite3
import sys
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS Variants (
    variation_id TEXT,
    gene TEXT NOT NULL,
    name TEXT,
    protein_change TEXT,
    position INTEGER,
    ref_aa TEXT,
    alt_aa TEXT,
    clinical_significance TEXT,
    review_status TEXT,
    last_evaluated TEXT,
    variation_type TEXT
);

CREATE INDEX IF NOT EXISTS idx_variants_gene ON Variants(gene);
CREATE INDEX IF NOT EXISTS idx_variants_gene_position ON Variants(gene, position);

CREATE TABLE IF NOT EXISTS ClinVarAccessions (
    variation_id TEXT,
    accession TEXT,
    clinical_significance TEXT,
    review_status TEXT,
    submitter TEXT,
    submission_date TEXT
);

CREATE INDEX IF NOT EXISTS idx_accessions_variation ON ClinVarAccessions(variation_id);
"""

INSERT_VARIANT = """
INSERT INTO Variants (variation_id, gene, name, protein_change, position, ref_aa, alt_aa, 
                      clinical_significance, review_status, last_evaluated, variation_type)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

INSERT_ACCESSION = """
INSERT INTO ClinVarAccessions (variation_id, accession, clinical_significance, review_status, 
                                submitter, submission_date)
VALUES (?, ?, ?, ?, ?, ?)
"""


def extract_protein_change(name: str) -> str | None:
    """Extract protein change from ClinVar name like 'NM_001365902:c.123G>A (p.Pro41Arg)'."""
    if not name:
        return None
    match = re.search(r"\((p\.[^)]+)\)", name)
    return match.group(1) if match else None


def import_clinvar(variant_file: Path, db_path: Path, batch_size: int = 10000):
    """Import variant_summary.txt.gz into SQLite database."""

    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript(SCHEMA)

    print(f"Importing {variant_file} into {db_path}")

    variant_count = 0
    accession_count = 0
    variants_batch = []
    accessions_batch = []

    with gzip.open(variant_file, "rt", encoding="utf-8") as f:
        header = f.readline().strip().lstrip("#")
        cols = header.split("\t")

        col_index = {col: i for i, col in enumerate(cols)}

        for line in f:
            fields = line.strip().split("\t")

            variation_id = fields[col_index["VariationID"]]
            gene = fields[col_index["GeneSymbol"]]
            name = fields[col_index["Name"]]
            protein_change = extract_protein_change(name)

            pos_field = fields[col_index.get("PositionVCF", col_index.get("Start", ""))]
            position = int(pos_field) if pos_field and pos_field.isdigit() else None

            ref_aa = fields[col_index.get("ReferenceAlleleVCF", col_index.get("ReferenceAllele", ""))]
            alt_aa = fields[col_index.get("AlternateAlleleVCF", col_index.get("AlternateAllele", ""))]

            clinical_significance = fields[col_index["ClinicalSignificance"]]
            review_status = fields[col_index["ReviewStatus"]]
            last_evaluated = fields[col_index["LastEvaluated"]]
            variation_type = fields[col_index["Type"]]

            variants_batch.append(
                (
                    variation_id,
                    gene,
                    name,
                    protein_change,
                    position,
                    ref_aa,
                    alt_aa,
                    clinical_significance,
                    review_status,
                    last_evaluated,
                    variation_type,
                )
            )

            rcv_accessions = fields[col_index.get("RCVaccession", "")].split("|")
            for rcv in rcv_accessions:
                if rcv:
                    accessions_batch.append((variation_id, rcv, clinical_significance, review_status, None, None))

            if len(variants_batch) >= batch_size:
                conn.executemany(INSERT_VARIANT, variants_batch)
                variant_count += len(variants_batch)
                variants_batch = []
                print(f"  Imported {variant_count} variants...", end="\r")

            if len(accessions_batch) >= batch_size:
                conn.executemany(INSERT_ACCESSION, accessions_batch)
                accession_count += len(accessions_batch)
                accessions_batch = []

    if variants_batch:
        conn.executemany(INSERT_VARIANT, variants_batch)
        variant_count += len(variants_batch)

    if accessions_batch:
        conn.executemany(INSERT_ACCESSION, accessions_batch)
        accession_count += len(accessions_batch)

    conn.commit()
    conn.execute("VACUUM")
    conn.close()

    print(f"\nDone! Imported {variant_count} variants and {accession_count} accessions.")
    print(f"Database: {db_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: import_clinvar.py <variant_summary.txt.gz> <output.db>")
        sys.exit(1)

    import_clinvar(Path(sys.argv[1]), Path(sys.argv[2]))
