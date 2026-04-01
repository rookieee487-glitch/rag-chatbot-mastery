# Day 4 — The RAG Chain

## Putting It All Together

RAG chain = retrieval + context injection + LLM generation

```
User query
    ↓
1. Embed query locally
    ↓
2. Retrieve top-4 chunks from ChromaDB
    ↓
3. Format chunks as context string
    ↓
4. Inject into system prompt
    ↓
5. Add conversation history
    ↓
6. Call Groq LLM → stream response
    ↓
7. Save to session history
```

---

## The Full chat() Function Annotated

```python
# From chat_service.py:
async def chat(session_id: str, user_message: str) -> AsyncGenerator[str, None]:

    # Step 1: Rate limit protection
    await rate_limiter.acquire()

    # Step 2: Retrieve relevant chunks
    context = _build_context(user_message)

    # Step 3: Trim history to fit token budget
    history = _trim_history(_sessions[session_id])

    # Step 4: Build message list
    messages = [
        SystemMessage(content=SYSTEM_PROMPT.format(
            context=context or "No documents uploaded yet."
        )),
        *history,                          # conversation so far
        HumanMessage(content=user_message) # new question
    ]

    # Step 5: Call LLM and stream
    full_response = ""
    async for chunk in llm.astream(messages):
        token = chunk.content
        full_response += token
        yield token    # ← sent to browser immediately

    # Step 6: Save to session history
    _sessions[session_id].append(HumanMessage(content=user_message))
    _sessions[session_id].append(AIMessage(content=full_response))

    # Step 7: Cap history at 20 messages
    if len(_sessions[session_id]) > 20:
        _sessions[session_id] = _sessions[session_id][-20:]
```

---

## Session Management

```python
# defaultdict(list) = automatically creates empty list for new session IDs
from collections import defaultdict
_sessions: dict[str, list] = defaultdict(list)

# Each session is identified by a UUID generated in chat.py:
session_id = req.session_id or str(uuid.uuid4())
```

Sessions are in-memory. If the server restarts, history is lost.
For production, you'd use Redis or a database.

---

## Why We Use defaultdict

```python
# Without defaultdict:
if session_id not in _sessions:
    _sessions[session_id] = []
_sessions[session_id].append(msg)

# With defaultdict(list) — same result, one line:
_sessions[session_id].append(msg)   # list auto-created if key missing
```
