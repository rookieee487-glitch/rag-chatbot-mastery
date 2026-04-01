"""Day 4 — ChromaDB. Install: pip install chromadb langchain-community"""
import os, shutil
from langchain_community.vectorstores import Chroma
from langchain.schema import Document
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from langchain_core.embeddings import Embeddings
from typing import List

# Wrapper so LangChain can use ChromaDB's built-in embedder
class LocalEmbeddings(Embeddings):
    def __init__(self):
        self._fn = DefaultEmbeddingFunction()
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [[float(x) for x in v] for v in self._fn(texts)]
    def embed_query(self, text: str) -> List[float]:
        return [float(x) for x in self._fn([text])[0]]

# Clean slate
DB_PATH = "./demo_vectorstore"
if os.path.exists(DB_PATH):
    shutil.rmtree(DB_PATH)

embeddings = LocalEmbeddings()
vs = Chroma(persist_directory=DB_PATH, embedding_function=embeddings, collection_name="demo")


# SECTION 1: Add documents
docs = [
    Document(page_content="Python was created by Guido van Rossum in 1991.",
             metadata={"topic": "python", "file_id": "file1"}),
    Document(page_content="FastAPI is built on top of Starlette and Pydantic.",
             metadata={"topic": "python", "file_id": "file1"}),
    Document(page_content="The Eiffel Tower is 330 meters tall.",
             metadata={"topic": "paris", "file_id": "file2"}),
    Document(page_content="Paris is the capital of France.",
             metadata={"topic": "paris", "file_id": "file2"}),
    Document(page_content="LangChain makes it easy to build LLM applications.",
             metadata={"topic": "ai", "file_id": "file3"}),
    Document(page_content="ChromaDB is a local vector database for AI apps.",
             metadata={"topic": "ai", "file_id": "file3"}),
]
vs.add_documents(docs)
print(f"Added {len(docs)} documents")


# SECTION 2: Similarity search
print("\n--- Similarity Search ---")
results = vs.similarity_search("What is LangChain?", k=2)
for doc in results:
    print(f"  [{doc.metadata['topic']}] {doc.page_content}")


# SECTION 3: MMR search (diverse results)
print("\n--- MMR Search ---")
retriever = vs.as_retriever(search_type="mmr", search_kwargs={"k": 3, "fetch_k": 6})
results = retriever.invoke("Python programming and AI")
for doc in results:
    print(f"  [{doc.metadata['topic']}] {doc.page_content}")


# SECTION 4: Filter by metadata
print("\n--- Metadata Filter ---")
results = vs.similarity_search("buildings", k=3, filter={"topic": "paris"})
for doc in results:
    print(f"  {doc.page_content}")


# SECTION 5: Delete by file_id (our delete pattern)
print("\n--- Delete file2 docs ---")
all_data = vs.get(include=["metadatas"])
ids_to_delete = [
    all_data["ids"][i]
    for i, meta in enumerate(all_data["metadatas"])
    if meta.get("file_id") == "file2"
]
print(f"Deleting {len(ids_to_delete)} chunks from file2")
if ids_to_delete:
    vs.delete(ids=ids_to_delete)

remaining = vs.get(include=["metadatas"])
print(f"Remaining: {len(remaining['ids'])} docs")

# Cleanup
shutil.rmtree(DB_PATH)
