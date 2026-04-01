"""Day 3 — Embeddings and Vector Space. Install: pip install chromadb"""
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
import numpy as np

ef = DefaultEmbeddingFunction()

# SECTION 1: Create embeddings and see their shape
texts = [
    "The quick brown fox jumps over the lazy dog",
    "A fast auburn fox leaps above a sleepy canine",  # similar meaning
    "Python is a programming language",               # different topic
    "Machine learning uses neural networks",
]

embeddings = ef(texts)
print(f"Number of embeddings: {len(embeddings)}")
print(f"Vector dimensions: {len(embeddings[0])}")
print(f"First 5 values of text[0]: {[round(x,3) for x in embeddings[0][:5]]}")


# SECTION 2: Compute cosine similarity manually
def cosine_similarity(a, b):
    a, b = np.array(a), np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

print("\n--- Similarity Matrix ---")
for i, t1 in enumerate(texts):
    for j, t2 in enumerate(texts):
        if i < j:
            sim = cosine_similarity(embeddings[i], embeddings[j])
            label = "SIMILAR" if sim > 0.7 else "different"
            print(f"  [{sim:.3f}] {label}: {t1[:30]!r} vs {t2[:30]!r}")


# SECTION 3: Semantic search (mini version of what ChromaDB does)
def semantic_search(query: str, documents: list[str], top_k: int = 2) -> list[tuple]:
    query_emb = ef([query])[0]
    doc_embs = ef(documents)

    scores = [(cosine_similarity(query_emb, d), doc) for d, doc in zip(doc_embs, documents)]
    scores.sort(reverse=True)
    return scores[:top_k]

corpus = [
    "Python was created by Guido van Rossum in 1991.",
    "FastAPI is a modern web framework for Python.",
    "The Eiffel Tower is located in Paris, France.",
    "LangChain helps build LLM applications.",
    "Machine learning models learn from data.",
]

print("\n--- Semantic Search ---")
queries = ["Who created Python?", "How to build AI apps?", "Famous landmarks in Europe?"]
for q in queries:
    results = semantic_search(q, corpus)
    print(f"\nQuery: {q!r}")
    for score, doc in results:
        print(f"  [{score:.3f}] {doc}")
