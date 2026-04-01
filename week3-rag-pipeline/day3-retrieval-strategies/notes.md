# Day 3 — Retrieval Strategies

## What Is Retrieval?

Given a user question, find the most relevant document chunks from ChromaDB.

---

## Two Retrieval Strategies

### 1. Similarity Search (basic)
Return the k most similar chunks by cosine similarity.
```python
retriever = vs.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 4}
)
```
Problem: All 4 chunks might say the same thing (redundant context).

### 2. MMR — Maximal Marginal Relevance (what we use)
Return diverse and relevant chunks.
```python
# From our document_processor.py:
retriever = vs.as_retriever(
    search_type="mmr",
    search_kwargs={"k": 4, "fetch_k": 12}
)
```

MMR algorithm:
1. Fetch top 12 candidates by similarity
2. Of those 12, pick 4 that are relevant AND maximally different from each other

Result: Better coverage, less redundancy.

---

## The Full Retrieval Flow

```python
# From chat_service.py:
def _build_context(query: str) -> str:
    try:
        retriever = get_retriever()
        docs = retriever.invoke(query)     # ← runs the retrieval
        if not docs:
            return ""
        parts = []
        for i, doc in enumerate(docs, 1):
            src = doc.metadata.get("source_file", "unknown")
            parts.append(f"[{i}] (from {src}):\n{doc.page_content}")
        return "\n\n".join(parts)
    except Exception:
        return ""
```

The context string looks like:
```
[1] (from policy.pdf):
Refunds are processed within 5-7 business days...

[2] (from faq.txt):
To initiate a refund, contact support@company.com...
```

This gets injected into the system prompt as `{context}`.

---

## Why Wrap in try/except?

If no documents have been uploaded yet, `get_retriever()` would fail or return nothing.
We catch the exception and return empty string → system prompt says "No documents uploaded yet."
The LLM still answers from general knowledge.
