"""Day 3.2 — Text Splitting"""
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

text = """
Machine learning is a subset of artificial intelligence that enables computers to learn
from experience without being explicitly programmed. It focuses on developing computer
programs that can access data and use it to learn for themselves.

The process begins with data collection. High-quality, relevant data is crucial for
training effective models. Data scientists spend significant time cleaning and
preprocessing this data before it can be used.

Feature engineering is the process of using domain knowledge to extract features from
raw data. These features are then used as inputs to machine learning algorithms.
Good features can dramatically improve model performance.

Model training involves feeding data to an algorithm so it can learn patterns.
Common algorithms include decision trees, random forests, and neural networks.
Each has strengths and weaknesses depending on the problem type.

Evaluation metrics help measure model performance. Common metrics include accuracy,
precision, recall, and F1 score. The choice of metric depends on the business problem
and the cost of false positives versus false negatives.
""".strip()

# SECTION 1: Basic splitting
print("=== Basic Splitting ===")
splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=30)
chunks = splitter.create_documents([text])
print(f"Original text: {len(text)} chars")
print(f"Chunks created: {len(chunks)}")
for i, chunk in enumerate(chunks):
    print(f"  Chunk {i+1}: {len(chunk.page_content)} chars | {chunk.page_content[:60]!r}...")

# SECTION 2: See overlap in action
print("\n=== Overlap Demonstration ===")
simple_text = "Sentence one here. Sentence two here. Sentence three here. Sentence four here."
splitter2 = RecursiveCharacterTextSplitter(chunk_size=40, chunk_overlap=10, separators=[". ", " "])
chunks2 = splitter2.create_documents([simple_text])
for i, c in enumerate(chunks2):
    print(f"  Chunk {i+1}: {c.page_content!r}")

# SECTION 3: Splitting existing documents (with metadata preserved)
print("\n=== Split Documents (metadata preserved) ===")
doc = Document(page_content=text, metadata={"source_file": "ml_notes.txt", "file_id": "abc123"})
splitter3 = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=30)
split_docs = splitter3.split_documents([doc])
print(f"Input: 1 doc | Output: {len(split_docs)} chunks")
print(f"First chunk metadata: {split_docs[0].metadata}")
print(f"Last chunk metadata: {split_docs[-1].metadata}")

# SECTION 4: Experiment with different chunk sizes
print("\n=== Chunk Size Comparison ===")
for size in [100, 300, 500, 1000]:
    s = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=size//10)
    c = s.create_documents([text])
    print(f"  chunk_size={size}: {len(c)} chunks, avg {sum(len(x.page_content) for x in c)//len(c)} chars/chunk")
