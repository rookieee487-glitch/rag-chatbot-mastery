# Day 5 — Week 4 Capstone: Rebuild From Memory

## The Challenge

Rebuild the entire personal chatbot from scratch WITHOUT looking at the original code.

Use only:
- Your notes from this study plan
- The FastAPI and LangChain documentation
- Your own memory of the concepts

---

## What to Build

```
my-chatbot/
├── app/
│   ├── main.py           (FastAPI app, CORS, lifespan, static files)
│   ├── config.py         (Settings from .env)
│   ├── api/
│   │   ├── chat.py       (SSE streaming endpoint)
│   │   └── documents.py  (Upload / list / delete)
│   ├── core/
│   │   ├── llm.py        (ChatGroq factory)
│   │   └── rate_limiter.py (Sliding window)
│   └── services/
│       ├── chat_service.py       (RAG + history + streaming)
│       └── document_processor.py (Load → split → embed → store)
├── frontend/
│   └── index.html        (Chat UI with streaming + upload)
├── .env
└── pyproject.toml
```

---

## Milestones

**Milestone 1** (Day 5 morning): Backend working
- [ ] `GET /health` returns `{"status": "ok"}`
- [ ] `POST /api/documents/upload` saves and indexes a .txt file
- [ ] `POST /api/chat/stream` streams a response

**Milestone 2** (Day 5 afternoon): Full integration
- [ ] Upload a PDF, ask a question about it, get a grounded answer
- [ ] Conversation history works across multiple messages
- [ ] Rate limiter prevents more than 25 req/min

**Milestone 3** (stretch): Polish
- [ ] Frontend renders streaming tokens in real-time
- [ ] File list shows uploaded documents
- [ ] Rate status indicator in sidebar

---

## You've Done This

Every piece of this was covered in Weeks 1-4. You built each component as an exercise.
Now put them together. This is the real learning.

Push your rebuilt chatbot as `week4-production-patterns/day5-capstone/my-chatbot/`
