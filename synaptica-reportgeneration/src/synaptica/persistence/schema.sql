-- Synaptica SQLite Schema
-- Used for ClinVar (Synaptica.db) and Citations (citations.db) databases.

-- ClinVar Variants table: filtered to Synaptica gene panel only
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

-- ClinVar SCV submission accessions
CREATE TABLE IF NOT EXISTS ClinVarAccessions (
    variation_id TEXT,
    accession TEXT,
    clinical_significance TEXT,
    review_status TEXT,
    submitter TEXT,
    submission_date TEXT
);

CREATE INDEX IF NOT EXISTS idx_accessions_variation ON ClinVarAccessions(variation_id);

-- PubMed citation metadata
CREATE TABLE IF NOT EXISTS citations (
    pubmed_id TEXT PRIMARY KEY,
    title TEXT,
    authors TEXT,
    journal TEXT,
    year INTEGER,
    volume TEXT,
    pages TEXT,
    abstract TEXT,
    doi TEXT,
    pmc_id TEXT,
    citation_count INTEGER,
    publication_type TEXT DEFAULT 'journal_article'
);
