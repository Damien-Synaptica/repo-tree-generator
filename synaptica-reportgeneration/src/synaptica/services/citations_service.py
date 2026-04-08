"""Citations update service.

Extracts all PubMed IDs referenced across annotation outputs, checks which
are missing from the local citations.db, and fetches their metadata from
the NCBI Entrez E-Utilities API.
"""

import time
from pathlib import Path

import requests
from lxml import etree

from synaptica.analysis.pmid_extractor import extract_all_pmids
from synaptica.persistence.repositories import CitationsRepository
from synaptica.persistence.sqlite import get_connection
from synaptica.utils.logging import get_logger

logger = get_logger("service.citations")

ENTREZ_EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
BATCH_SIZE = 200


def update_citations(synaptica_path: str, citations_db: str) -> None:
    """Fetch missing citation metadata from PubMed for all PMIDs in annotations.

    Args:
        synaptica_path: Root annotation output directory.
        citations_db: Path to citations.db SQLite file.
    """
    _ensure_citations_table(citations_db)

    repo = CitationsRepository(citations_db)
    existing_pmids = set(repo.get_all_pmids())

    logger.info("Extracting PMIDs from annotation files...")
    all_pmids = extract_all_pmids(synaptica_path)
    missing = all_pmids - existing_pmids

    if not missing:
        logger.info("All %d PMIDs already in database", len(all_pmids))
        return

    logger.info("Fetching %d missing citations from PubMed (%d already cached)", len(missing), len(existing_pmids))

    pmid_list = sorted(missing)
    fetched = 0

    for i in range(0, len(pmid_list), BATCH_SIZE):
        batch = pmid_list[i : i + BATCH_SIZE]
        try:
            citations = _fetch_batch(batch)
            if citations:
                repo.insert_citations(citations)
                fetched += len(citations)
                logger.info("Fetched %d/%d citations", fetched, len(missing))
        except Exception:
            logger.exception("Failed to fetch batch starting at index %d", i)

        # Rate-limit to respect NCBI guidelines (max 3 requests/sec without API key)
        time.sleep(0.4)

    logger.info("Citations update complete: %d new entries added", fetched)


def _fetch_batch(pmids: list[str]) -> list[tuple]:
    """Fetch citation details from PubMed Entrez for a batch of PMIDs.

    Returns:
        List of tuples: (pubmed_id, title, authors, journal, year, volume, pages, abstract, doi)
    """
    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
        "rettype": "abstract",
    }
    resp = requests.get(ENTREZ_EFETCH, params=params, timeout=30)
    resp.raise_for_status()

    root = etree.fromstring(resp.content)
    citations = []

    for article in root.findall(".//PubmedArticle"):
        try:
            citation = _parse_article(article)
            if citation:
                citations.append(citation)
        except Exception:
            logger.debug("Failed to parse article XML", exc_info=True)

    # Also handle book articles
    for article in root.findall(".//PubmedBookArticle"):
        try:
            citation = _parse_book_article(article)
            if citation:
                citations.append(citation)
        except Exception:
            logger.debug("Failed to parse book article XML", exc_info=True)

    return citations


def _parse_article(article) -> tuple | None:
    """Parse a PubmedArticle XML element into a citation tuple."""
    pmid_el = article.find(".//PMID")
    if pmid_el is None:
        return None
    pmid = pmid_el.text

    medline = article.find(".//MedlineCitation/Article")
    if medline is None:
        return None

    title = _text(medline.find("ArticleTitle"))
    journal_el = medline.find("Journal/Title")
    journal = _text(journal_el)
    year_el = medline.find("Journal/JournalIssue/PubDate/Year")
    year = _text(year_el)
    volume_el = medline.find("Journal/JournalIssue/Volume")
    volume = _text(volume_el)
    pages_el = medline.find("Pagination/MedlinePgn")
    pages = _text(pages_el)

    # Authors
    author_list = medline.findall("AuthorList/Author")
    authors = []
    for auth in author_list:
        last = _text(auth.find("LastName"))
        initials = _text(auth.find("Initials"))
        if last:
            authors.append(f"{last} {initials}".strip())
    authors_str = ", ".join(authors)

    # Abstract
    abstract_parts = medline.findall("Abstract/AbstractText")
    abstract = " ".join(_text(p) for p in abstract_parts if _text(p))

    # DOI
    doi = ""
    for eid in article.findall(".//ArticleIdList/ArticleId"):
        if eid.get("IdType") == "doi":
            doi = eid.text or ""
            break

    return (pmid, title, authors_str, journal, year, volume, pages, abstract, doi)


def _parse_book_article(article) -> tuple | None:
    """Parse a PubmedBookArticle XML element."""
    pmid_el = article.find(".//PMID")
    if pmid_el is None:
        return None
    pmid = pmid_el.text

    book = article.find(".//BookDocument")
    if book is None:
        return None

    title = _text(book.find("ArticleTitle")) or _text(book.find("Book/BookTitle"))
    publisher = _text(book.find("Book/Publisher/PublisherName"))

    author_list = book.findall("AuthorList/Author")
    authors = []
    for auth in author_list:
        last = _text(auth.find("LastName"))
        initials = _text(auth.find("Initials"))
        if last:
            authors.append(f"{last} {initials}".strip())
    authors_str = ", ".join(authors)

    abstract_parts = book.findall("Abstract/AbstractText")
    abstract = " ".join(_text(p) for p in abstract_parts if _text(p))

    return (pmid, title, authors_str, publisher, "", "", "", abstract, "")


def _text(element) -> str:
    """Safely extract text from an XML element."""
    if element is None:
        return ""
    return (element.text or "").strip()


def _ensure_citations_table(db_path: str) -> None:
    """Create the citations table if it doesn't exist."""
    with get_connection(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS citations (
                pubmed_id TEXT PRIMARY KEY,
                title TEXT,
                authors TEXT,
                journal TEXT,
                year TEXT,
                volume TEXT,
                pages TEXT,
                abstract TEXT,
                doi TEXT
            )
        """)
        conn.commit()
