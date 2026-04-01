"""Day 1 — Async/Await Exercise. Run: python exercise.py"""
import asyncio, time


# SECTION 1: Sync vs Async speed comparison
async def async_fetch(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"{name} done"

async def demo_sequential():
    print("\n--- Sequential (slow) ---")
    start = time.time()
    r1 = await async_fetch("req-1", 1.0)
    r2 = await async_fetch("req-2", 1.0)
    print(f"{r1}, {r2} | Time: {time.time()-start:.1f}s")

async def demo_concurrent():
    print("\n--- Concurrent (fast) ---")
    start = time.time()
    r1, r2 = await asyncio.gather(
        async_fetch("req-1", 1.0),
        async_fetch("req-2", 1.0),
    )
    print(f"{r1}, {r2} | Time: {time.time()-start:.1f}s")


# SECTION 2: Async generator = how token streaming works
async def fake_token_stream(text: str):
    """Simulates llm.astream() — yields one word at a time."""
    for word in text.split():
        await asyncio.sleep(0.15)
        yield word + " "

async def demo_streaming():
    print("\n--- Token Streaming ---")
    print("Response: ", end="", flush=True)
    async for token in fake_token_stream("Hello from your AI assistant"):
        print(token, end="", flush=True)
    print()


# SECTION 3: asyncio.Lock = our rate limiter pattern
class SimpleLimiter:
    def __init__(self, max_rpm: int):
        self.max = max_rpm
        self.count = 0
        self._lock = asyncio.Lock()

    async def acquire(self):
        async with self._lock:
            self.count += 1
            if self.count > self.max:
                print(f"  ⛔ Rate limited at request {self.count}")
                await asyncio.sleep(0.5)
            else:
                print(f"  ✓ Request {self.count}/{self.max} OK")

async def demo_lock():
    print("\n--- asyncio.Lock Demo ---")
    limiter = SimpleLimiter(max_rpm=3)
    await asyncio.gather(*[limiter.acquire() for _ in range(5)])


async def main():
    await demo_sequential()
    await demo_concurrent()
    await demo_streaming()
    await demo_lock()

asyncio.run(main())
