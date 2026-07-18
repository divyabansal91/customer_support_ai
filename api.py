"""
Mectro AI Customer Support - Web API
======================================
Thin FastAPI layer over the existing 3-agent LangChain pipeline
(Intent Detection -> MySQL Database -> Response Generator).

This does NOT change the core agent logic in agents/ or main.py.
It simply exposes run_support_pipeline() over HTTP so a browser-based
chat UI (static/index.html) can call it, instead of running main.py
from the terminal.

Run:
    uvicorn api:app --reload --port 8000

Then open http://127.0.0.1:8000 in a browser.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from main import run_support_pipeline

app = FastAPI(
    title="Mectro AI Customer Support API",
    description="3-agent LangChain pipeline: Intent Detection -> MySQL Database -> Response Generator",
    version="1.0.0",
)

# Allow the frontend (served from the same app, but also useful if hosted
# separately during development) to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    query: str


class ChatResponse(BaseModel):
    query: str
    intent: str
    confidence: float
    db_found: bool
    final_response: str


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Run the full 3-agent pipeline for a single customer query."""
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query must not be empty.")

    try:
        result = run_support_pipeline(query)
    except Exception as exc:  # noqa: BLE001 - surface a clean error to the UI
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return ChatResponse(
        query=result.query,
        intent=result.intent,
        confidence=result.confidence,
        db_found=result.db_answer is not None,
        final_response=result.final_response,
    )


@app.get("/api/health")
def health():
    return {"status": "ok"}


# Serve the chat UI at the site root.
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def index():
    return FileResponse("static/index.html")
