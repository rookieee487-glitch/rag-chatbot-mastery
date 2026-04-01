# Day 4 Challenge

Build a mini document library using ChromaDB:
1. Index 5 Wikipedia-style paragraphs on different topics
2. Implement a `search(query, topic_filter=None)` that optionally filters by topic
3. Implement `delete_topic(topic)` to remove all docs of a topic
4. Show persistence: create the DB, close it, re-open it, verify data is still there
5. Compare results of `similarity_search` vs `mmr` search for the same query

Push as `challenge_solution.py`
