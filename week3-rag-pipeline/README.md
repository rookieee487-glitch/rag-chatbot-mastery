# Week 3 — The RAG Pipeline

RAG = Retrieval-Augmented Generation.
Instead of the LLM hallucinating, it answers from YOUR documents.

| Day | Concept | Where in Chatbot |
|-----|---------|-----------------|
| 1 | Document Loaders | `document_processor.py` — `PyPDFLoader`, `Docx2txtLoader`, `TextLoader` |
| 2 | Text Splitting | `document_processor.py` — `RecursiveCharacterTextSplitter` |
| 3 | Retrieval Strategies | `document_processor.py` — MMR, `get_retriever()` |
| 4 | RAG Chain | `chat_service.py` — `_build_context()` + `SYSTEM_PROMPT` |
| 5 | Mini-project | Full RAG pipeline from scratch |

## The RAG Loop

```
1. INDEXING (one-time, when file uploaded):
   File → Load → Split → Embed → Store in ChromaDB

2. RETRIEVAL (every query):
   Question → Embed → Search ChromaDB → Top 4 chunks

3. GENERATION (every query):
   System prompt + chunks + question → LLM → Answer
```
