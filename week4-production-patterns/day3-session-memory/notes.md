# Day 3 — Session Memory

## How Our Chatbot Remembers Conversations

```python
# From chat_service.py:
from collections import defaultdict

# Global in-memory store: session_id → list of messages
_sessions: dict[str, list] = defaultdict(list)
```

Every time a user sends a message:
1. We look up their `session_id` in `_sessions`
2. We append their message and the AI's response
3. Next message includes the full history (trimmed to fit token budget)

---

## The Token Budget Problem

If a conversation has 100 exchanges, the history alone could be 50,000 tokens.
Groq free tier allows 500k tokens/minute — but each REQUEST should be small.

Our solution: trim history to last ~1,500 tokens before each request.

```python
def _trim_history(messages: list, max_tokens: int = 1500) -> list:
    budget = max_tokens * 4  # chars estimate (1 token ≈ 4 chars)
    trimmed = []
    total = 0
    for msg in reversed(messages):        # start from NEWEST
        if total + len(msg.content) > budget:
            break
        trimmed.insert(0, msg)            # prepend to maintain order
        total += len(msg.content)
    return trimmed
```

Result: always keeps the most recent exchanges within budget.

---

## Session ID Generation

```python
# From chat.py:
import uuid
session_id = req.session_id or str(uuid.uuid4())
# e.g. "3f7c9e2a-1b4d-4f8a-9e3c-7d2b5a8f1c6e"
```

The browser stores this in `localStorage` and sends it with every request.
Same session_id → same conversation history.

---

## Limitations of In-Memory Sessions

Our implementation stores sessions in a Python dict in RAM.
This means:
- Server restart → all history lost
- Multi-process servers → sessions not shared between workers

Production alternatives:
- **Redis** — fast key-value store, great for sessions
- **Database (Postgres)** — for long-term history
- **Client-side** — browser stores history, sends with each request

For our personal use case, in-memory is perfectly fine.
