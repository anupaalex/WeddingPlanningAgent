# api/main.py — HTTP front end for the same pipeline as `python -m wedding_rag.app.ask`
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from wedding_rag.app.ask import handle
from wedding_rag.app.router import route
from wedding_rag.guardrails.budget import BudgetGuard, load_guard_config
from wedding_rag.llm.gemini_adapter import make_gemini
from wedding_rag.rag.hybrid import make_retriever
from wedding_rag.settings import CFG


class AskRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000,
                         examples=["how much does a celebrant cost"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the embedding model, indexes and Gemini client once, not per request.
    count, call = make_gemini()
    app.state.call = call
    app.state.guard = BudgetGuard(load_guard_config(), token_counter=count)
    app.state.retriever = await asyncio.to_thread(make_retriever, "hybrid")
    # One request at a time: the guard's spend reservations and the retriever's
    # DuckDB connection are not built for concurrent use.
    app.state.lock = asyncio.Lock()
    yield


app = FastAPI(title="Wedding Planning Assistant", version="0.1.0", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok", "profile": CFG.profile}


@app.post("/route")
def route_only(req: AskRequest):
    """Which path a message would take (rag / offer_budget / budget). No model calls."""
    return {"route": route(req.message)}


@app.post("/ask")
async def ask(req: AskRequest):
    s = app.state
    async with s.lock:
        try:
            return await handle(req.message, s.guard, s.call, s.retriever)
        except Exception as e:  # surface the reason instead of a bare 500
            raise HTTPException(status_code=500, detail=f"{type(e).__name__}: {e}")


@app.get("/spend")
def spend():
    """Spend so far according to the guard's ledger."""
    return {"summary": app.state.guard.summary()}
