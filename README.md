# RAG Chatbot Mastery — 4-Week Study Plan

> Learn every concept used in our personal chatbot: FastAPI + LangChain + ChromaDB + Groq.
> Each day = concept notes + working exercise + challenge to push.

---

## What You Will Build by Week 4

A personal AI chatbot that:
- Accepts PDF / DOCX / TXT files and answers questions from them
- Streams responses token-by-token like ChatGPT
- Remembers conversation history per session
- Protects free API keys with a rate limiter
- Has a dark-mode HTML/JS frontend with voice input

---

## Full Tech Stack Map

```
YOUR CHATBOT
│
├── FastAPI              → Python backend server
│   ├── APIRouter        → split routes into modules
│   ├── StreamingResponse → SSE token streaming
│   ├── UploadFile       → handle file uploads
│   ├── Middleware       → CORS
│   └── lifespan         → startup/shutdown hooks
│
├── Pydantic + pydantic-settings
│   └── Settings(BaseSettings) → reads .env, type-validates config
│
├── LangChain            → AI orchestration
│   ├── ChatGroq         → Groq LLM API (llama-3.3-70b-versatile)
│   ├── PyPDFLoader      → read PDFs
│   ├── Docx2txtLoader   → read Word docs
│   ├── TextLoader       → read txt/md
│   ├── RecursiveCharacterTextSplitter → chunk text
│   ├── Chroma           → vector store integration
│   ├── HumanMessage / AIMessage / SystemMessage → chat messages
│   └── Embeddings base class → interface for embedding models
│
├── ChromaDB             → local vector database (disk-persistent)
│   └── DefaultEmbeddingFunction → ONNX-based embeddings (all-MiniLM-L6-v2)
│
├── Python asyncio
│   ├── async def / await → non-blocking LLM calls
│   ├── async generators  → token streaming
│   └── asyncio.Lock      → thread-safe rate limiter
│
├── Python stdlib
│   ├── collections.deque / defaultdict
│   ├── hashlib.md5       → file identity
│   ├── pathlib.Path      → file path handling
│   └── uuid              → session IDs
│
└── Vanilla JS Frontend
    ├── fetch + ReadableStream → SSE from browser
    ├── FormData          → multipart file upload
    ├── Web Speech API    → voice input
    ├── SpeechSynthesis   → TTS output
    └── Drag & Drop API   → file upload UX
```

---

## 4-Week Schedule

| Week | Theme | You Learn | You Build |
|------|-------|-----------|-----------|
| 1 | Python Foundations | async, Pydantic, FastAPI | File-upload echo server |
| 2 | AI Fundamentals | LLMs, prompts, embeddings, ChromaDB | Semantic search CLI |
| 3 | RAG Pipeline | Document loaders, chunking, retrieval | Full RAG Q&A CLI |
| 4 | Production | Rate limiting, SSE, sessions, frontend | Rebuild full chatbot |

---

## Folder Structure

```
rag-chatbot-mastery/
├── README.md              ← you are here
├── week1-python-foundations/
│   ├── README.md
│   ├── day1-python-async/     notes.md + exercise.py + challenge.md
│   ├── day2-pydantic-settings/
│   ├── day3-fastapi-basics/
│   ├── day4-fastapi-advanced/
│   └── day5-project/
├── week2-ai-fundamentals/
│   ├── day1-llms-and-prompts/
│   ├── day2-langchain-core/
│   ├── day3-embeddings-and-vectors/
│   ├── day4-chromadb/
│   └── day5-project/
├── week3-rag-pipeline/
│   ├── day1-document-loaders/
│   ├── day2-text-splitting/
│   ├── day3-retrieval-strategies/
│   ├── day4-rag-chain/
│   └── day5-project/
└── week4-production-patterns/
    ├── day1-rate-limiting/
    ├── day2-streaming-sse/
    ├── day3-session-memory/
    ├── day4-frontend-integration/
    └── day5-capstone/
```

---

## How to Use This

1. Each morning: read `notes.md` in the day's folder (15-20 min)
2. Run `exercise.py` — read every line, run it, modify it to test your understanding
3. Complete `challenge.md` before moving on — this is where real learning happens
4. Push your work to your learning repo


Personal Study Flow (Use This Daily)

When you come with notes:

1. Pick small section
2. Read slowly
3. Ask “WHY”
4. Answer in your own words
5. Run code
6. Break it
7. Connect to your project
8. Come ask doubts

---

## Prerequisites

- Python basics (functions, classes, lists, dicts, loops)
- Command line basics
- Poetry installed: `pip install poetry`
- Groq free API key: https://console.groq.com
