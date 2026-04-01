# Day 1 — Rate Limiting

## Why Rate Limit?

Groq free tier: 30 requests/minute, 14,400/day
Without rate limiting:
- Many simultaneous users → exceed 30 rpm → all requests fail
- Too many requests in a day → API key suspended

---

## Our Implementation: Sliding Window

```python
# From rate_limiter.py:
class RateLimiter:
    def __init__(self, max_requests_per_minute: int = 25):
        self.max_rpm = max_requests_per_minute
        self.request_times: Deque[float] = deque()  # timestamps of recent requests
        self.daily_count = 0
        self.daily_reset = time.time() + 86400
        self._lock = asyncio.Lock()   # thread safety

    async def acquire(self) -> None:
        async with self._lock:
            now = time.time()

            # Daily reset
            if now >= self.daily_reset:
                self.daily_count = 0
                self.daily_reset = now + 86400

            # Daily cap
            if self.daily_count >= 14000:
                raise RuntimeError("Daily request limit reached.")

            # Sliding 60-second window
            while self.request_times and now - self.request_times[0] > 60:
                self.request_times.popleft()   # remove timestamps older than 60s

            if len(self.request_times) >= self.max_rpm:
                # Must wait — sleep until the oldest request exits the window
                sleep_for = 60 - (now - self.request_times[0]) + 0.1
                await asyncio.sleep(sleep_for)
                # Clean up after sleeping
                now = time.time()
                while self.request_times and now - self.request_times[0] > 60:
                    self.request_times.popleft()

            # Record this request
            self.request_times.append(time.time())
            self.daily_count += 1
```

---

## Sliding Window vs Fixed Window

Fixed window (simpler, worse):
```
Minute 1: slots 0-30 → 30 requests OK
Minute 2: new slots 30-60 → another 30 requests OK
Problem: 60 requests in 2 seconds (30 at end of minute 1, 30 at start of minute 2)
```

Sliding window (better):
```
"In any 60-second period, max 25 requests"
Always checks: how many requests in the LAST 60 seconds?
Can never burst past the limit
```

---

## asyncio.Lock — Why Critical

Without lock:
```
Request A checks: 24 requests this minute → OK to proceed
Request B checks: 24 requests this minute → OK to proceed  (same moment!)
Both requests made → 26 total → rate limit exceeded!
```

With lock:
```
Request A acquires lock → checks 24 → adds → releases lock
Request B waits → acquires lock → checks 25 → waits → eventually proceeds
```
