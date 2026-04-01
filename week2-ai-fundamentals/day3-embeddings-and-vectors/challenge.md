# Day 3 Challenge

Build a `SimpleVectorStore` class without ChromaDB:
1. `add(text: str, metadata: dict)` — embeds and stores text + metadata
2. `search(query: str, top_k: int) -> list[dict]` — returns top_k most similar
3. `delete(index: int)` — removes an entry

Test it by adding 10 sentences from any topic and searching for 3 different queries.
Compare results to what ChromaDB would return (you can use both and compare).

Push as `challenge_solution.py`
