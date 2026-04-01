"""Day 4.1 — Rate Limiting patterns"""
import asyncio, time
from collections import deque


# SECTION 1: Our exact rate limiter from the chatbot
class RateLimiter:
    def __init__(self, max_rpm: int = 25):
        self.max_rpm = max_rpm
        self.request_times = deque()
        self.daily_count = 0
        self.daily_reset = time.time() + 86400
        self._lock = asyncio.Lock()

    async def acquire(self):
        async with self._lock:
            now = time.time()
            if now >= self.daily_reset:
                self.daily_count = 0
                self.daily_reset = now + 86400
            if self.daily_count >= 14000:
                raise RuntimeError("Daily limit reached")
            while self.request_times and now - self.request_times[0] > 60:
                self.request_times.popleft()
            if len(self.request_times) >= self.max_rpm:
                sleep_for = 60 - (now - self.request_times[0]) + 0.1
                print(f"  [limiter] Rate limit hit, sleeping {sleep_for:.1f}s")
                await asyncio.sleep(sleep_for)
                now = time.time()
                while self.request_times and now - self.request_times[0] > 60:
                    self.request_times.popleft()
            self.request_times.append(time.time())
            self.daily_count += 1

    def status(self) -> dict:
        now = time.time()
        while self.request_times and now - self.request_times[0] > 60:
            self.request_times.popleft()
        return {
            "requests_this_minute": len(self.request_times),
            "max_per_minute": self.max_rpm,
            "daily_count": self.daily_count,
        }


# SECTION 2: Test it
async def simulate_requests(limiter: RateLimiter, n: int, label: str):
    print(f"\n--- {label}: sending {n} requests ---")
    start = time.time()
    for i in range(n):
        await limiter.acquire()
        print(f"  Request {i+1} OK | status: {limiter.status()}")
    elapsed = time.time() - start
    print(f"Total time for {n} requests: {elapsed:.2f}s")


async def main():
    # Limiter with max 5 rpm for fast demo
    limiter = RateLimiter(max_rpm=5)

    # First 5 should be instant
    await simulate_requests(limiter, 5, "First burst")

    # 6th should wait
    print("\n--- One more request (should wait) ---")
    await limiter.acquire()
    print("  Request 6 OK after waiting")


asyncio.run(main())
