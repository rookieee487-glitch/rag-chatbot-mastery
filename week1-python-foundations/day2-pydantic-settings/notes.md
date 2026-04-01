# Day 2 — Pydantic + pydantic-settings

## What Is Pydantic?
Pydantic validates and parses data using Python type hints.
It's used in two ways in our chatbot:

1. **Request validation** — `ChatRequest(BaseModel)` in `chat.py`
2. **Config loading** — `Settings(BaseSettings)` in `config.py`

---

## Part 1: Pydantic BaseModel (Request bodies)

```python
# From our chat.py:
from pydantic import BaseModel

class ChatRequest(BaseModel):
    session_id: str = ""   # optional, defaults to ""
    message: str           # required

# FastAPI automatically parses JSON body into this
@router.post("/stream")
async def stream_chat(req: ChatRequest):
    print(req.message)      # already validated, typed
    print(req.session_id)
```

If the client sends `{"message": 123}`, Pydantic converts 123 → "123".
If the client sends `{}` (missing `message`), FastAPI returns a 422 error automatically.

---

## Part 2: pydantic-settings (Config from .env)

```python
# From our config.py:
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    groq_api_key: str = Field(..., env="GROQ_API_KEY")
    #                    ^^^
    #                    ... means REQUIRED — no default

    chunk_size: int = Field(500, env="CHUNK_SIZE")
    #                       ^^^
    #                       500 is the default if not in .env

    class Config:
        env_file = ".env"          # read from this file
        env_file_encoding = "utf-8"
        extra = "ignore"           # ignore unknown keys

settings = Settings()   # reads .env on import
```

Your `.env` file:
```
GROQ_API_KEY=gsk_abc123
CHUNK_SIZE=500
```

Anywhere in the app: `from app.config import settings; settings.groq_api_key`

---

## Why This Pattern Is Good

- No hardcoded secrets in code
- Type validation (if CHUNK_SIZE="abc" in .env, it raises an error at startup)
- IDE autocomplete works (settings.groq_api_key, not os.environ["GROQ_API_KEY"])
- Single source of truth — change `.env`, entire app updates
