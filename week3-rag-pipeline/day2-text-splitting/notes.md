# Day 2 — Text Splitting

## Why Split?

LLMs have context window limits. You can't feed a 50-page PDF to the LLM.
You split it into chunks, embed each chunk, and retrieve only the relevant ones.

---

## RecursiveCharacterTextSplitter — Our Splitter

```python
from langchain.text_splitter import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,       # max chars per chunk (we use 500)
    chunk_overlap=50,     # chars to repeat at chunk boundaries
    separators=["\n\n", "\n", ". ", " ", ""],
)
```

### How it works (the "recursive" part):

```
Try to split on \n\n (paragraph break) first
  If chunks still too big → split on \n (line break)
    If still too big → split on ". " (sentence)
      If still too big → split on " " (word)
        If still too big → split on "" (character)
```

It prefers natural boundaries. A 500-char chunk will break at a paragraph
if possible, not in the middle of a sentence.

---

## Chunk Overlap — Why It Matters

```
Text: |AAAAAAAAAAAA|BBBBBBBBBBBBB|CCCCCCCCCCCCC|

Without overlap:
Chunk 1: AAAAAAAAAAAA
Chunk 2: BBBBBBBBBBBBB
Problem: what if a sentence starts in chunk 1 and ends in chunk 2?

With overlap=50:
Chunk 1: AAAAAAAAAAAA + last 50 chars of A...
Chunk 2: ...last 50 chars of A + BBBBBBBBBBBBB
```

Overlap ensures no information is lost at chunk boundaries.

---

## Our Settings: chunk_size=500, overlap=50

Why these numbers?
- 500 chars ≈ 125 tokens ≈ 2-3 paragraphs — enough context per chunk
- 50 chars overlap ≈ half a sentence — prevents boundary information loss
- With 4 chunks retrieved: 4 × 500 = 2000 chars ≈ 500 tokens of context

You can tune these in `.env`: `CHUNK_SIZE=500`, `CHUNK_OVERLAP=50`
