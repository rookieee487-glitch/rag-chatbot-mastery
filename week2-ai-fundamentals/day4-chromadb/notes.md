# Day 4 — ChromaDB

## What Is ChromaDB?

ChromaDB is an open-source vector database that:
- Stores text + embeddings + metadata together
- Persists to disk (your index survives restarts)
- Has built-in similarity search
- Runs 100% locally (no cloud needed)

---

## How We Use It

```python
# From document_processor.py:
from langchain_community.vectorstores import Chroma

def _get_vectorstore(embeddings) -> Chroma:
    return Chroma(
        persist_directory="./data/vectorstore",  # ← saved here on disk
        embedding_function=embeddings,
        collection_name="personal_docs",         # ← like a table name
    )

# Adding documents:
vectorstore.add_documents(chunks)   # chunks = list of LangChain Document objects

# Searching:
retriever = vectorstore.as_retriever(
    search_type="mmr",              # ← Maximal Marginal Relevance
    search_kwargs={"k": 4, "fetch_k": 12},
)
docs = retriever.invoke("what is the refund policy?")
```

---

## MMR — Maximal Marginal Relevance

Regular similarity search returns the 4 MOST SIMILAR chunks.
Problem: all 4 might say the same thing (redundant).

MMR returns diverse results:
- Still finds relevant chunks
- But penalises redundancy
- Result: broader coverage of the document

```
fetch_k=12  → initially fetch 12 candidates
k=4         → from those 12, pick 4 that are relevant AND diverse
```

---

## Document Metadata

Every chunk stores metadata we can filter by:

```python
# We set this in ingest_file():
chunk.metadata["source_file"] = "policy.pdf"
chunk.metadata["file_id"] = "abc123hash"

# Retrieved chunks include it:
for doc in docs:
    print(doc.page_content)           # the text
    print(doc.metadata["source_file"]) # which file it came from
```

We use `file_id` (MD5 hash of file) to delete all chunks from one file:

```python
def delete_file_from_store(file_id: str):
    results = vs.get(include=["metadatas"])
    ids_to_delete = [
        results["ids"][i]
        for i, meta in enumerate(results["metadatas"])
        if meta.get("file_id") == file_id
    ]
    vs.delete(ids=ids_to_delete)
```

---

## LangChain Document Object

```python
from langchain.schema import Document

doc = Document(
    page_content="The refund policy states 30 days...",
    metadata={"source_file": "policy.pdf", "page": 2}
)
```

This is what loaders produce, splitters take as input, and the vector store stores.
