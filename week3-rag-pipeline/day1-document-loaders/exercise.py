"""Day 3.1 — Document Loaders"""
import os, hashlib, tempfile
from pathlib import Path
from langchain_community.document_loaders import TextLoader


# SECTION 1: Create test files and load them
sample_texts = {
    "science.txt": """Photosynthesis is the process by which plants convert sunlight into food.
It occurs in the chloroplasts using carbon dioxide and water.
The byproduct is oxygen, which is released into the atmosphere.
Scientists have studied this process since the 18th century.""",

    "history.txt": """The French Revolution began in 1789 and lasted until 1799.
It fundamentally transformed French society and government.
Key events include the storming of the Bastille and the Reign of Terror.
Napoleon Bonaparte rose to power in its aftermath.""",
}

with tempfile.TemporaryDirectory() as tmpdir:
    # Create test files
    for name, content in sample_texts.items():
        path = os.path.join(tmpdir, name)
        with open(path, "w") as f:
            f.write(content)

    # Load them
    print("=== Loading Documents ===")
    for name in sample_texts:
        loader = TextLoader(os.path.join(tmpdir, name), encoding="utf-8")
        docs = loader.load()
        print(f"\n{name}:")
        print(f"  Documents loaded: {len(docs)}")
        print(f"  Content length: {len(docs[0].page_content)} chars")
        print(f"  Metadata: {docs[0].metadata}")
        print(f"  Preview: {docs[0].page_content[:80]!r}...")

    # SECTION 2: File hashing (our file_id pattern)
    print("\n=== File Hashing ===")
    for name in sample_texts:
        path = os.path.join(tmpdir, name)
        with open(path, "rb") as f:
            file_id = hashlib.md5(f.read()).hexdigest()
        print(f"  {name} → {file_id}")


# SECTION 3: Metadata enrichment (what we do in ingest_file)
def enrich_docs(docs, filename, file_id):
    """Add our custom metadata to each document."""
    for doc in docs:
        doc.metadata["source_file"] = filename
        doc.metadata["file_id"] = file_id
        doc.metadata["char_count"] = len(doc.page_content)
    return docs

from langchain.schema import Document
test_docs = [Document(page_content="Some text about Python.", metadata={"source": "test.txt"})]
enriched = enrich_docs(test_docs, "test.txt", "abc123")
print(f"\n=== Enriched Metadata ===")
print(enriched[0].metadata)


# SECTION 4: Supported extensions check (our validation pattern)
SUPPORTED = {".pdf", ".txt", ".docx", ".md"}

test_files = ["report.pdf", "notes.txt", "data.xlsx", "doc.docx", "readme.md", "image.png"]
print("\n=== Extension Validation ===")
for f in test_files:
    ext = Path(f).suffix.lower()
    status = "✓ supported" if ext in SUPPORTED else "✗ rejected"
    print(f"  {f} → {status}")
