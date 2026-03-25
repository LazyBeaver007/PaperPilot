from enum import Enum
from typing import List, Optional

from pydantic import BaseModel


class PaperStatus(str, Enum):
    NEW = "new"
    INDEXED = "indexed"
    SUMMARIZED = "summarized"


class Paper(BaseModel):
    id: str
    title: str
    authors: List[str]
    year: Optional[int] = None
    status: PaperStatus
    summary: str | None = None


class PaperListResponse(BaseModel):
    papers: List[Paper]


class JobStatusEnum(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Job(BaseModel):
    id: str
    type: str
    status: JobStatusEnum
    message: Optional[str] = None


class CrawlParams(BaseModel):
    year: Optional[int] = None
    max_results: Optional[int] = None


class ChatRequest(BaseModel):
    query: str


class ChatEvent(BaseModel):
    type: str
    content: Optional[str] = None
    sources: Optional[List[str]] = None
    error: Optional[str] = None
