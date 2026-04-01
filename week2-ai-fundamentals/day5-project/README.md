# Day 5 — Week 2 Mini Project

## Build: Semantic Document Search

Build a script that:
1. Takes a folder of `.txt` files
2. Embeds all of them into ChromaDB
3. Provides an interactive search loop: type a query, see top 3 results with scores
4. Shows which file each result came from
5. Handles `exit` to quit

### What You'll Practice
- ChromaDB persistence
- Local embeddings
- Metadata for source tracking
- Interactive async CLI

### Stretch Goal
Add a `--ask` mode that calls the Groq LLM with retrieved context:
```
python search.py --folder docs/ --ask "What does the document say about X?"
```

Push your project under `week2-ai-fundamentals/day5-project/`
