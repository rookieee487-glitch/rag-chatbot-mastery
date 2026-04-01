# Week 1 — Python Foundations for AI Apps

Every single file in the chatbot uses these patterns. Master them first.

| Day | Concept | Where It Appears in the Chatbot |
|-----|---------|----------------------------------|
| 1 | Python async/await | `rate_limiter.py` — `async def`, `asyncio.Lock`, `async for` |
| 2 | Pydantic + pydantic-settings | `config.py` — `Settings(BaseSettings)`, `.env` parsing |
| 3 | FastAPI basics | `main.py` — app, routers, CORS, lifespan |
| 4 | FastAPI advanced | `chat.py`, `documents.py` — `StreamingResponse`, `UploadFile` |
| 5 | Mini-project | Build file-upload + echo server from scratch |
