# Day 1 — Document Loaders

## What Are Document Loaders?

They convert files into LangChain `Document` objects:
```
Document(
    page_content = "The text content...",
    metadata = {"source": "file.pdf", "page": 0}
)
```

## The Three Loaders We Use

### PDF Loader
```python
from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader("document.pdf")
docs = loader.load()
# Returns one Document per PAGE
# Each doc.metadata["page"] = page number
```

### DOCX Loader
```python
from langchain_community.document_loaders import Docx2txtLoader

loader = Docx2txtLoader("report.docx")
docs = loader.load()
# Returns ONE Document for the whole file
```

### Text Loader
```python
from langchain_community.document_loaders import TextLoader

loader = TextLoader("notes.txt", encoding="utf-8")
docs = loader.load()
# Returns ONE Document for the whole file
```

## How We Pick the Right Loader

```python
# From document_processor.py:
if ext == ".pdf":
    loader = PyPDFLoader(filepath)
elif ext == ".docx":
    loader = Docx2txtLoader(filepath)
else:  # .txt, .md
    loader = TextLoader(filepath, encoding="utf-8")

raw_docs = loader.load()
```

## File Hashing for Identity Tracking

```python
import hashlib

def _file_hash(filepath: str) -> str:
    with open(filepath, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()
```

Why? When deleting a file from ChromaDB, we need to find all its chunks.
We store the MD5 hash as `file_id` in metadata — then delete by `file_id`.

If you re-upload the same file, it gets the same hash — useful for deduplication.
