from utils import is_useful
import arxiv
import json
import os
import time
from datetime import datetime
from pathlib import Path
import ssl
import urllib.request

import certifi

SEARCH_QUERY = 'cat:cs.LG OR cat:cs.AI OR cat:cs.CL'  # Machine Learning, AI, NLP
PROJECT_ROOT = Path(__file__).resolve().parent
SAVE_DIR = PROJECT_ROOT / "papers_db"

if not SAVE_DIR.exists():
    SAVE_DIR.mkdir(parents=True, exist_ok=True)


def _configure_ssl_context() -> None:
    """Configure urllib to use a certifi-backed SSL context.

    The arxiv library uses urllib.urlretrieve under the hood, which relies on
    the global opener. Installing a custom HTTPSHandler here ensures that
    certificate verification uses the bundled CA store instead of a potentially
    misconfigured system store.
    """

    cafile = certifi.where()
    context = ssl.create_default_context(cafile=cafile)
    https_handler = urllib.request.HTTPSHandler(context=context)
    opener = urllib.request.build_opener(https_handler)
    urllib.request.install_opener(opener)


def run_crawler(max_results: int = 50, year: int | None = None):
    # Ensure SSL verification works reliably across environments.
    _configure_ssl_context()

    # Build a date-constrained arXiv query for a single year filter.
    query = SEARCH_QUERY
    if year is not None:
        if year < 1991 or year > datetime.now().year:
            raise ValueError("year must be between 1991 and the current year")
        # arXiv date format: YYYYMMDDHHMM; full-year bounds.
        date_from = f"{year}01010000"
        date_to = f"{year}12312359"
        query = f"({SEARCH_QUERY}) AND submittedDate:[{date_from} TO {date_to}]"

    aClient = arxiv.Client()
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate
    )

    results = aClient.results(search)
    accepted = 0
    skipped_existing = 0
    skipped_irrelevant = 0
    failed = 0

    for result in results:
        published_year = result.published.year
        paper_id = result.entry_id.split('/')[-1]
        meta_path = SAVE_DIR / f"{paper_id}.json"
        pdf_path = SAVE_DIR / f"{paper_id}.pdf"

        # Skip already harvested papers to avoid re-downloading the same PDFs.
        if meta_path.exists() or pdf_path.exists():
            print(f"\nSkipping already harvested paper: {paper_id} ({published_year})")
            skipped_existing += 1
            continue
        print(f"\nChecking: {result.title} ({published_year})")

        try:
            if not is_useful(result.title, result.summary):
                print("-> Skipped as low priority.")
                skipped_irrelevant += 1
                continue

            print("-> Approved. Downloading PDF...")

            metadata = {
                "id": paper_id,
                "title": result.title,
                "authors": [a.name for a in result.authors],
                "published": result.published.isoformat(),
                "summary": result.summary,
                "pdf_url": result.pdf_url,
            }

            with meta_path.open("w", encoding="utf-8") as f:
                json.dump(metadata, f)

            result.download_pdf(dirpath=str(SAVE_DIR), filename=f"{paper_id}.pdf")
            accepted += 1
            print("-> Done.")

            
            time.sleep(2)
        except Exception as exc:
            failed += 1
            print(f"-> Failed to process {paper_id}: {exc}")
            if meta_path.exists() and not pdf_path.exists():
                meta_path.unlink(missing_ok=True)

    print(
        f"\nCrawler summary: accepted={accepted}, skipped_existing={skipped_existing}, "
        f"skipped_irrelevant={skipped_irrelevant}, failed={failed}"
    )

            


if __name__ == "__main__":
    run_crawler(max_results=20)
