# Day 3 — Embeddings and Vector Space

## What Is an Embedding?

An embedding is a list of numbers (a vector) that represents the meaning of text.

```
"dog" → [0.2, -0.1, 0.8, 0.3, ...]   (384 numbers with all-MiniLM-L6-v2)
"cat" → [0.2, -0.1, 0.7, 0.4, ...]   ← similar to dog!
"car" → [-0.5, 0.9, -0.2, 0.1, ...]  ← very different
```

Similar meanings → similar vectors → close in vector space.

This is how our chatbot finds relevant document chunks: it embeds the question
and finds the chunks whose embeddings are closest.

---

## How We Create Embeddings

```python
# From document_processor.py:
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

class ChromaDefaultEmbeddings:
    def __init__(self):
        self._fn = DefaultEmbeddingFunction()  # uses all-MiniLM-L6-v2 via ONNX

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [[float(x) for x in v] for v in self._fn(texts)]

    def embed_query(self, text: str) -> list[float]:
        return [float(x) for x in self._fn([text])[0]]
```

- `embed_documents` → called when indexing document chunks
- `embed_query` → called when searching (for the user's question)

---

## Cosine Similarity — How "closeness" is measured

```
similarity = cos(angle between vectors)

1.0  = identical meaning
0.9+ = very similar
0.5  = somewhat related
0.0  = completely unrelated
```

You don't calculate this manually — ChromaDB does it for you.

---

## Why Local Embeddings?

We use ChromaDB's built-in ONNX embeddings (not an API) because:
- **Free** — no API calls, no rate limits, no cost
- **Fast** — runs locally on CPU
- **Private** — documents never leave your machine
- **Same model** — `all-MiniLM-L6-v2` is industry standard for RAG

If you wanted to use OpenAI embeddings instead:
```python
from langchain_openai import OpenAIEmbeddings
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
# Costs ~$0.02 per million tokens
```

---

## The Full Embedding Pipeline

```
Document text
     ↓
Split into 500-char chunks
     ↓
Each chunk → embedding model → [384 numbers]
     ↓
Stored in ChromaDB (vector + original text + metadata)

At query time:
User question → embedding → [384 numbers]
     ↓
ChromaDB finds top-4 nearest vectors
     ↓
Returns those chunks → fed to LLM as context
```
