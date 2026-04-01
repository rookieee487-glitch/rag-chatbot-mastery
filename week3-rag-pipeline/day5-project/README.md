# Day 5 — Week 3 Project

## Build: Full RAG Document Q&A CLI

Build a command-line RAG chatbot that:
1. Reads `.txt` files from a `docs/` folder on startup
2. Indexes them all into ChromaDB (persistent)
3. Provides an interactive chat loop
4. Shows which document each answer came from
5. Supports `clear` command to reset history
6. Supports `list` command to show indexed files

### Bonus
- Add `add <filename>` command to index new files during the session
- Add `score` command to show retrieval scores for the last query

### What to Push
Your `rag_cli.py` + a `docs/` folder with 3-5 test text files.

This is your Week 3 capstone. By now you've built 80% of the chatbot backend manually!
