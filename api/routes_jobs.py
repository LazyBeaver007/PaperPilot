from typing import Dict

from fastapi import APIRouter, BackgroundTasks, HTTPException

from api.schemas import CrawlParams, Job, JobStatusEnum
from services import crawler_service, ingestor_service


router = APIRouter(tags=["jobs"])

_jobs: Dict[str, Job] = {}


def _run_crawl(job_id: str, params: CrawlParams | None = None) -> None:
    job = _jobs[job_id]
    job.status = JobStatusEnum.RUNNING
    try:
        if params is None:
            crawler_service.run_crawler_job()
        else:
            crawler_service.run_crawler_job(
                max_results=params.max_results,
                year=params.year,
            )
        job.status = JobStatusEnum.COMPLETED
    except Exception as exc:  # pragma: no cover - best-effort logging
        job.status = JobStatusEnum.FAILED
        job.message = str(exc)


def _run_index(job_id: str) -> None:
    job = _jobs[job_id]
    job.status = JobStatusEnum.RUNNING
    try:
        ingestor_service.run_ingestor_job()
        job.status = JobStatusEnum.COMPLETED
    except Exception as exc:  # pragma: no cover - best-effort logging
        job.status = JobStatusEnum.FAILED
        job.message = str(exc)


@router.post("/jobs/crawl", response_model=Job)
async def start_crawl(background_tasks: BackgroundTasks, params: CrawlParams | None = None) -> Job:
    job_id = f"crawl-"  # ID will be completed by len
    job_id = f"crawl-{len(_jobs) + 1}"
    job = Job(id=job_id, type="crawl", status=JobStatusEnum.PENDING)
    _jobs[job_id] = job

    background_tasks.add_task(_run_crawl, job_id, params)
    return job


@router.post("/jobs/index", response_model=Job)
async def start_index(background_tasks: BackgroundTasks) -> Job:
    job_id = f"index-{len(_jobs) + 1}"
    job = Job(id=job_id, type="index", status=JobStatusEnum.PENDING)
    _jobs[job_id] = job

    background_tasks.add_task(_run_index, job_id)
    return job


@router.get("/jobs/{job_id}", response_model=Job)
async def get_job(job_id: str) -> Job:
    job = _jobs.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
