# Day 3 — FastAPI Basics

## What Is FastAPI?
A modern Python web framework. "Fast" means two things:
1. Fast to write (less boilerplate than Flask/Django)
2. Fast to run (async, based on Starlette)

---

## Our app/main.py — Explained Line by Line

```python
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager

# LIFESPAN — runs code at startup and shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # STARTUP: runs before first request
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("data/vectorstore", exist_ok=True)
    yield  # <-- app runs here
    # SHUTDOWN: runs when server stops (cleanup goes here)

app = FastAPI(title="Personal Chatbot", lifespan=lifespan)

# CORS — allows your HTML frontend (different port) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],    # in production: list specific domains
    allow_methods=["*"],
    allow_headers=["*"],
)

# ROUTERS — include modular route groups
app.include_router(chat_router)
app.include_router(docs_router)

# STATIC FILES — serves frontend/css, frontend/js
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# ROOT — serves the HTML page
@app.get("/")
async def root():
    return FileResponse("frontend/index.html")
```

---

## APIRouter — Splitting Routes into Modules

```python
# In app/api/chat.py:
router = APIRouter(prefix="/api/chat", tags=["chat"])

@router.get("/status")        # → GET /api/chat/status
@router.post("/stream")       # → POST /api/chat/stream
@router.get("/history/{id}")  # → GET /api/chat/history/abc123
@router.delete("/history/{id}")
```

The `prefix` means you don't repeat `/api/chat` on every route.

---

## HTTP Methods and When to Use Them

| Method | Use for | Our Usage |
|--------|---------|-----------|
| GET | Read data | get history, list docs, status |
| POST | Create / trigger action | send chat message, upload doc |
| DELETE | Remove data | clear history, delete doc |

---

## Path Parameters vs Query Parameters

```python
@router.get("/history/{session_id}")      # path param
async def history(session_id: str):       # extracted from URL

@router.get("/search")                    # query param
async def search(q: str, limit: int = 10):  # ?q=hello&limit=5
```
