# Day 1 — LLMs and Prompt Engineering

## What Is an LLM?

A Large Language Model is a neural network trained to predict the next token.
You send it a sequence of text → it generates more text.

Key parameters:
- `temperature` — creativity (0.0 = deterministic, 1.0 = creative, we use 0.3)
- `max_tokens` — maximum length of response (we use 2000)
- `model` — which model (`llama-3.3-70b-versatile` on Groq free tier)

---

## Chat Format — Messages

Modern LLMs use a 3-role message format:

```
SystemMessage  → sets behaviour / persona (sent once at the start)
HumanMessage   → user's message
AIMessage      → LLM's response
```

```python
# From our chat_service.py:
from langchain.schema import HumanMessage, AIMessage, SystemMessage

messages = [
    SystemMessage(content="You are a helpful assistant with access to documents."),
    HumanMessage(content="What does the document say about refunds?"),
    AIMessage(content="According to the document, refunds take 5-7 days..."),
    HumanMessage(content="What about exchanges?"),   # new question
]
```

The LLM sees the full conversation history and responds in context.

---

## Our System Prompt — Annotated

```python
SYSTEM_PROMPT = """You are a knowledgeable personal assistant with access to the user's documents.

Rules:
1. Answer ONLY from the provided context when the question relates to the documents.
   ↑ Prevents hallucination — LLM must use real data

2. If context is empty or irrelevant, answer from your general knowledge but say so.
   ↑ Graceful degradation when no docs uploaded

3. Be concise — keep answers under 300 words unless depth is essential.
   ↑ Saves tokens (= saves money / rate limit quota)

4. Never hallucinate citations. If you cite something, it must be in the context.
   ↑ Critical for RAG — no making up sources

5. Be warm, natural, and conversational.

Context from documents:
{context}            ← filled in at runtime with retrieved chunks
"""
```

---

## Token Counting and Why It Matters

1 token ≈ 4 characters (English text).

Groq free tier: 500,000 tokens/minute
Our budget per request: 2,000 tokens output + ~4,000 tokens input = ~6,000 tokens

```python
# From chat_service.py — we trim history to stay within budget:
def _trim_history(messages: list, max_tokens: int = 1500) -> list:
    budget = max_tokens * 4   # rough chars estimate
    trimmed = []
    total = 0
    for msg in reversed(messages):
        if total + len(msg.content) > budget:
            break
        trimmed.insert(0, msg)
        total += len(msg.content)
    return trimmed
```

---

## Prompt Engineering Tips

| Technique | Example | Why |
|-----------|---------|-----|
| Role priming | "You are a..." | Sets expected behaviour |
| Explicit rules | "Answer ONLY from..." | Prevents hallucination |
| Output constraints | "Keep under 300 words" | Controls token usage |
| Fallback instruction | "If unsure, say so" | Prevents confident wrong answers |
| Context injection | `{context}` placeholder | Grounds answers in real data |
