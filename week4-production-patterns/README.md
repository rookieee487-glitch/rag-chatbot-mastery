# Week 4 — Production Patterns

The AI works. Now make it production-ready.

| Day | Concept | Where in Chatbot |
|-----|---------|-----------------|
| 1 | Rate Limiting | `rate_limiter.py` — sliding window, daily cap |
| 2 | SSE Streaming | `chat.py` — `StreamingResponse`, `event_stream()` |
| 3 | Session Memory | `chat_service.py` — `_sessions`, `_trim_history` |
| 4 | Frontend Integration | `frontend/` — SSE client, voice, drag-drop |
| 5 | Capstone | Rebuild the full chatbot from memory |
