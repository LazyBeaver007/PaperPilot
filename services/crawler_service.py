from typing import Optional

from crawler import run_crawler


DEFAULT_MAX_RESULTS = 50


def run_crawler_job(
    max_results: Optional[int] = None,
    year: Optional[int] = None,
) -> None:
    """Run the crawler with a configurable max_results and optional year filter.

    
    """

    value = max_results or DEFAULT_MAX_RESULTS
    run_crawler(max_results=value, year=year)
