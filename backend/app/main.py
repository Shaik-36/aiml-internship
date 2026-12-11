"""
The HTTP layer.

The browser only ever talks to this. This is the only process that knows the
API key, and the key never travels to the browser, because anything sent to
a browser can be read by whoever is using it.
"""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import Any, Dict

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.models import ModelUnavailable
from app.rag import Index, build_chain

MAX_QUESTION = 500

index = Index()
chain = None


def rebuild() -> None:
    """Read the documents and build the chain. Safe to call more than once."""
    global chain
    index.build()
    chain = build_chain(index)


def ensure_ready() -> None:
    """
    Build the index if it is not built yet.

    Startup normally does this. But a test client that is not used as a
    context manager never fires startup, and that silently gives you an empty
    index and a confusing failure. Checking here costs nothing and means the
    app works however it was started.
    """
    if chain is None or not index.ready:
        rebuild()


@asynccontextmanager
async def lifespan(app: FastAPI):
    rebuild()
    yield


app = FastAPI(title="Onboarding assistant", version="0.1.0", lifespan=lifespan)

# The frontend runs on a different port, so the browser treats it as a
# different site and blocks the request unless we say otherwise.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in
                   os.environ.get("ALLOWED_ORIGINS",
                                  "http://localhost:3000,http://127.0.0.1:3000").split(",")],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class Question(BaseModel):
    question: str = Field(..., description="What to ask the documentation")


@app.get("/api/health")
def health() -> Dict[str, Any]:
    """Open this first when anything is wrong. It answers most questions."""
    ensure_ready()
    return {
        "ok": True,
        "documents": len(index.documents),
        "chunks": len(index.chunks),
        "indexed": index.ready,
        "mode": "model" if os.environ.get("GROQ_API_KEY", "").strip() else "demo",
    }


@app.get("/api/search")
def search(q: str = "", k: int = 4) -> Dict[str, Any]:
    """
    The chunks a question retrieves, without asking a model.

    Use this when an answer is wrong. If the chunks here are wrong, the model
    never had a chance, and the problem is retrieval rather than generation.
    That distinction saves a lot of wasted time.
    """
    ensure_ready()
    q = q.strip()
    if not q:
        return {"query": q, "results": []}
    return {
        "query": q,
        "results": [
            {"source": d.metadata.get("source"), "text": d.page_content}
            for d in index.search(q, k=k)
        ],
    }


@app.post("/api/ask")
def ask(payload: Question) -> Any:
    ensure_ready()
    question = payload.question.strip()
    if not question:
        return JSONResponse({"error": "ask something"}, status_code=400)
    if len(question) > MAX_QUESTION:
        return JSONResponse(
            {"error": f"questions are limited to {MAX_QUESTION} characters"},
            status_code=413)
    if not index.ready:
        return JSONResponse(
            {"error": "no documentation is indexed, so there is nothing to "
                      "answer from. Check that the docs folder exists."},
            status_code=503)

    sources = [d.metadata.get("source") for d in index.search(question)]
    try:
        answer = chain.invoke(question)
    except ModelUnavailable as err:
        return JSONResponse({"error": str(err)}, status_code=502)

    return {
        "answer": answer,
        "sources": sorted(set(s for s in sources if s)),
        "mode": "model" if os.environ.get("GROQ_API_KEY", "").strip() else "demo",
    }


@app.post("/api/reindex")
def reindex() -> Dict[str, Any]:
    """Re-read the docs folder. Call this after you edit documentation."""
    rebuild()
    return {"ok": True, "documents": len(index.documents), "chunks": len(index.chunks)}


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception) -> JSONResponse:
    """
    Anything we did not predict still comes back as a sentence.

    A blank 500 tells whoever is using the app nothing at all, and tells you
    nothing either. The real error is in the terminal running uvicorn.
    """
    return JSONResponse(
        {"error": "something broke on the server",
         "where": request.url.path,
         "hint": "The full error is in the terminal running uvicorn."},
        status_code=500)
