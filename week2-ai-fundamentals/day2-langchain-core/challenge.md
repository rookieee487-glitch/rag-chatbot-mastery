# Day 2 Challenge

Build a `ChatSession` class that:
1. Stores conversation history as a list of LangChain messages
2. Has a `chat(message)` async method that calls the LLM and stores both messages
3. Has a `clear()` method to reset history
4. Trims history to last 10 exchanges automatically
5. Tracks total tokens used (estimate as len(content) // 4)

```python
session = ChatSession(system_prompt="You are helpful.")
response = await session.chat("Hello!")
print(response)
response2 = await session.chat("What did I just say?")
print(response2)
print(f"Token estimate: {session.token_count}")
```
