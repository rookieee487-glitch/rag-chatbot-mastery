# Day 3.4 Challenge

Extend the RAG chain with:
1. Source citation — after the answer, print which documents were used
2. Confidence filter — only use chunks with similarity score > 0.5 (use `similarity_search_with_score`)
3. No-context fallback — if no relevant chunks found, answer from general knowledge but label it clearly
4. Session summary — after 5 exchanges, ask the LLM to summarise the conversation

Push as `challenge_solution.py`
