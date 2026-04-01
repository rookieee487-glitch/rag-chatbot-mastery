# Day 1 Challenge

Build an async function that fetches multiple URLs concurrently with a 5s timeout each.

```python
import asyncio, httpx

async def fetch_all(urls: list[str]) -> list[str]:
    # TODO: use httpx.AsyncClient, asyncio.gather
    pass

asyncio.run(fetch_all([
    "https://httpbin.org/delay/1",
    "https://httpbin.org/get",
]))
```

Install: `pip install httpx`
Push your solution as `challenge_solution.py`
