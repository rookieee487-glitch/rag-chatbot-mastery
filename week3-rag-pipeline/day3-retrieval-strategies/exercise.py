"""Day 3.3 — Retrieval Strategies. Compare similarity vs MMR."""
import os, shutil
from langchain_community.vectorstores import Chroma
from langchain.schema import Document
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from langchain_core.embeddings import Embeddings
from typing import List

class LocalEmbeddings(Embeddings):
    def __init__(self): self._fn = DefaultEmbeddingFunction()
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [[float(x) for x in v] for v in self._fn(texts)]
    def embed_query(self, text: str) -> List[float]:
        return [float(x) for x in self._fn([text])[0]]

DB_PATH = "./retrieval_demo_db"
if os.path.exists(DB_PATH): shutil.rmtree(DB_PATH)

vs = Chroma(persist_directory=DB_PATH, embedding_function=LocalEmbeddings(), collection_name="test")

# Add redundant + diverse docs to test MMR vs similarity
docs = [
    # PYTHON topic (4 similar docs)
    Document(page_content="Python is a high-level interpreted programming language.", metadata={"topic": "python"}),
    Document(page_content="Python was designed by Guido van Rossum.", metadata={"topic": "python"}),
    Document(page_content="Python is widely used for web development and data science.", metadata={"topic": "python"}),
    Document(page_content="Python syntax emphasises code readability.", metadata={"topic": "python"}),
    # FASTAPI topic
    Document(page_content="FastAPI is a modern Python web framework for building APIs.", metadata={"topic": "fastapi"}),
    Document(page_content="FastAPI supports async/await and uses Pydantic for validation.", metadata={"topic": "fastapi"}),
    # AI topic
    Document(page_content="LangChain provides a unified interface for LLM applications.", metadata={"topic": "ai"}),
    Document(page_content="ChromaDB is a vector database for storing embeddings.", metadata={"topic": "ai"}),
]
vs.add_documents(docs)

query = "Python programming tools"
print(f"Query: {query!r}\n")

# Similarity search — likely returns 4 Python-topic docs (redundant)
print("--- Similarity Search (k=4) ---")
sim_results = vs.similarity_search(query, k=4)
for doc in sim_results:
    print(f"  [{doc.metadata['topic']}] {doc.page_content[:70]}")

# MMR search — returns diverse docs
print("\n--- MMR Search (k=4, fetch_k=8) ---")
mmr_retriever = vs.as_retriever(search_type="mmr", search_kwargs={"k": 4, "fetch_k": 8})
mmr_results = mmr_retriever.invoke(query)
for doc in mmr_results:
    print(f"  [{doc.metadata['topic']}] {doc.page_content[:70]}")

topics_sim = [d.metadata["topic"] for d in sim_results]
topics_mmr = [d.metadata["topic"] for d in mmr_results]
print(f"\nSimilarity topics: {topics_sim}")
print(f"MMR topics:        {topics_mmr}")
print(f"Unique topics (sim): {len(set(topics_sim))} | MMR: {len(set(topics_mmr))}")

shutil.rmtree(DB_PATH)
