from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes_papers import router as papers_router
from api.routes_jobs import router as jobs_router
from api.routes_chat import router as chat_router


app = FastAPI(title="PaperPilot")

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(papers_router, prefix="/api")
app.include_router(jobs_router, prefix="/api")
app.include_router(chat_router, prefix="/api")


@app.get("/")
async def root() -> dict:
    return {"message": "PaperPilot API is running"}
