"""Day 3 — FastAPI Basics. Run: uvicorn exercise:app --reload"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from contextlib import asynccontextmanager
from typing import Optional
import uvicorn

# In-memory storage (no database needed)
messages_db: dict[str, list] = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Server starting up...")
    yield
    print("Server shutting down...")

app = FastAPI(title="Learning FastAPI", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Models ────────────────────────────────────────────────────────────────
class Message(BaseModel):
    content: str
    role: str = "user"


# ── Routes ────────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {"message": "FastAPI learning server", "docs": "/docs"}

@app.get("/health")
async def health():
    return {"status": "ok", "sessions": len(messages_db)}


# Path parameter
@app.get("/session/{session_id}/messages")
async def get_messages(session_id: str):
    return {"session_id": session_id, "messages": messages_db.get(session_id, [])}


# POST with body
@app.post("/session/{session_id}/messages")
async def add_message(session_id: str, msg: Message):
    if session_id not in messages_db:
        messages_db[session_id] = []
    messages_db[session_id].append(msg.model_dump())
    return {"added": True, "total": len(messages_db[session_id])}


# DELETE
@app.delete("/session/{session_id}")
async def clear_session(session_id: str):
    if session_id not in messages_db:
        raise HTTPException(404, f"Session {session_id!r} not found")
    del messages_db[session_id]
    return {"cleared": True}


# Query parameters
@app.get("/session/{session_id}/messages/search")
async def search_messages(session_id: str, q: str, limit: int = 10):
    msgs = messages_db.get(session_id, [])
    filtered = [m for m in msgs if q.lower() in m["content"].lower()]
    return {"results": filtered[:limit], "total": len(filtered)}


if __name__ == "__main__":
    uvicorn.run("exercise:app", reload=True)
    # Then open: http://localhost:8000/docs
