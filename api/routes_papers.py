from typing import List

from fastapi import APIRouter, HTTPException

from api.schemas import Paper, PaperListResponse, PaperStatus
from services import db_service


router = APIRouter(tags=["papers"])


@router.get("/papers", response_model=PaperListResponse)
async def list_papers(
    q: str | None = None,
    year: int | None = None,
) -> PaperListResponse:
    metadata_list = db_service.get_all_paper_metadata()

    papers: List[Paper] = []
    for meta in metadata_list:
        paper_id = meta.get("id") or meta.get("paper_id")
        if not paper_id:
            continue

        title = str(meta.get("title") or "Untitled")
        raw_authors = meta.get("authors", [])
        if isinstance(raw_authors, list):
            authors = [str(author) for author in raw_authors]
        elif isinstance(raw_authors, str):
            authors = [raw_authors]
        else:
            authors = []
        summary_value = meta.get("summary")
        summary = str(summary_value) if summary_value is not None else None
        paper_year = db_service._parse_year(meta.get("published"))  # type: ignore[attr-defined]

        # Year-based filtering
        if year is not None and paper_year != year:
            continue

        # Simple text search over title, authors, and summary
        if q:
            needle = q.lower()
            haystack = " ".join(
                [
                    title or "",
                    " ".join(authors) if isinstance(authors, list) else str(authors),
                    summary or "",
                ]
            ).lower()
            if needle not in haystack:
                continue
        status_str = db_service.get_paper_status(paper_id)

        try:
            status = PaperStatus(status_str)
        except ValueError:
            status = PaperStatus.NEW

        papers.append(
            Paper(
                id=paper_id,
                title=title,
                authors=authors,
                year=paper_year or None,
                status=status,
                summary=summary,
            )
        )

    return PaperListResponse(papers=papers)


@router.get("/papers/{paper_id}", response_model=Paper)
async def get_paper(paper_id: str) -> Paper:
    meta = db_service.get_paper_metadata(paper_id)
    if meta is None:
        raise HTTPException(status_code=404, detail="Paper not found")

    title = str(meta.get("title") or "Untitled")
    raw_authors = meta.get("authors", [])
    if isinstance(raw_authors, list):
        authors = [str(author) for author in raw_authors]
    elif isinstance(raw_authors, str):
        authors = [raw_authors]
    else:
        authors = []
    summary_value = meta.get("summary")
    summary = str(summary_value) if summary_value is not None else None
    year = db_service._parse_year(meta.get("published"))  # type: ignore[attr-defined]
    status_str = db_service.get_paper_status(paper_id)

    try:
        status = PaperStatus(status_str)
    except ValueError:
        status = PaperStatus.NEW

    return Paper(
        id=paper_id,
        title=title,
        authors=authors,
        year=year or None,
        status=status,
        summary=summary,
    )
