import json
from typing import AsyncGenerator, Dict

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from api.schemas import ChatRequest
from services import rag_service


router = APIRouter(tags=["chat"])


@router.post("/chat/stream")
async def chat_stream(body: ChatRequest) -> StreamingResponse:
    """Stream RAG responses as Server-Sent Events (SSE)."""

    async def event_generator() -> AsyncGenerator[str, None]:
        for event in rag_service.stream_rag_query(body.query):
            # Each event is a JSON object with a 'type' field
            payload: Dict = event
            data = json.dumps(payload)
            yield f"data: {data}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
