# Day 1 — Python Async / Await

## Why It Matters

LLM API calls take 1-5 seconds. Sync Python blocks everything while waiting.
With async, Python pauses at slow operations and handles other requests.

## The 3 Core Concepts

### 1. async def
```python
# Sync — blocks the whole program
def slow():
    time.sleep(2)
    return "done"

# Async — yields control while waiting
async def fast():
    await asyncio.sleep(2)
    return "done"
```

### 2. await
Only usable inside `async def`. Pauses the current coroutine, lets others run.

### 3. async for — how our chatbot streams tokens
```python
# In chat_service.py:
async for chunk in llm.astream(messages):
    token = chunk.content
    yield token   # sent to browser immediately
```

## asyncio.Lock — Thread Safety
```python
# In rate_limiter.py:
self._lock = asyncio.Lock()

async def acquire(self):
    async with self._lock:   # only ONE request passes at a time
        # safe to read/write counters here
```

## Flow in Our Chatbot
```
Browser sends message
      ↓
FastAPI async endpoint
      ↓
await rate_limiter.acquire()    ← waits if at limit
      ↓
_build_context()                ← local, sync, fast
      ↓
async for chunk in llm.astream()← yields tokens
      ↓
SSE stream to browser
```

## Mental Model
Async = a chef who puts bread in toaster, chops vegetables while waiting,
comes back when toast pops. Sync = stares at toaster doing nothing.

---
---
---

# Indeapth Notes

## First — Why Should YOU Care About This?

You're building a chatbot. Every time a user sends a message, your server has to:
1. Call the Groq API (takes ~1-3 seconds over the internet)
2. Wait for the response
3. Send it back

Now imagine 5 people use your chatbot at the same time.

**Sync Python** — Person 1 sends message → server freezes → persons 2, 3, 4, 5 all wait → person 1 gets answer → now person 2 goes → etc. Total wait for person 5: maybe 15 seconds. For doing nothing.

**Async Python** — Person 1 sends message → server starts waiting for Groq → *while waiting*, handles person 2 → handles person 3 → Groq responds to person 1 → sends it back → continues. Everyone gets served in ~3 seconds.

That's the entire reason async exists. **It's not magic. It's just better waiting.**

---

## The Mental Model Your Notes Give Is Good — Let Me Make It Unbreakable

Your notes say: *"Async = chef who puts bread in toaster, chops vegetables while waiting."*

Let me extend this because this analogy breaks people later:

The chef is **one person**. One brain. One pair of hands. At any moment they are doing *exactly one thing*.

The trick is that *waiting* and *doing* are different. While the toast is toasting, the chef isn't doing anything useful — *unless they choose to*. Async is just the choice to do something useful during the wait.

**This is critical:** Python async is NOT parallelism. You don't get two chefs. You get one chef who is smarter about when they wait vs when they work.

This will save you from a bug you will definitely hit later — when you try to use async to speed up CPU work (like processing an image or calculating something heavy) and it does absolutely nothing. Async only helps with *waiting*, not with *working*.

---

## Now Let's Go Line by Line on Your Notes

### Concept 1: `async def`

```python
def slow():
    time.sleep(2)
    return "done"
```

When this runs — Python freezes for 2 seconds. Nothing else can happen. `time.sleep` is like the chef staring at the toaster. Literally doing nothing, blocking everyone.

```python
async def fast():
    await asyncio.sleep(2)
    return "done"
```

Here `asyncio.sleep(2)` is a *signal* to Python: "I'm going to be waiting for 2 seconds, you can go do other things." Python takes that offer and runs something else. After 2 seconds it comes back and finishes this function.

**The question you should be asking right now:** What makes `asyncio.sleep` different from `time.sleep`? Why does one yield control and the other doesn't?

The answer: `asyncio.sleep` is an **awaitable** — it was specifically written to cooperate with the async system. `time.sleep` is a regular C function that knows nothing about Python's async machinery. It just freezes the thread.

**Practical rule you'll use forever:** Any time you want to use a slow operation inside async code, you need the async version of it. `time.sleep` → `asyncio.sleep`. `requests.get` → `httpx.AsyncClient.get`. `open(file)` in a loop → `aiofiles.open`. If you use the sync version by mistake, your whole server freezes and you won't immediately know why.

---

### Concept 2: `await`

Your notes say: *"Only usable inside async def. Pauses the current coroutine, lets others run."*

This is correct. Now let me give you the thing your notes don't say:

**`await` is a handshake.** When you write `await something()`, you're saying: "I trust that `something()` is cooperative — that it will give control back when it's done waiting." If `something()` is NOT cooperative (i.e. it's a sync function that does blocking work), the `await` keyword does nothing useful. You've written `await` on something that doesn't know how to yield.

This is a silent bug. Python won't warn you. Your code will look async but behave sync.

**How to recognise legitimate awaitables:** They're either `async def` functions, objects that implement `__await__`, or things explicitly designed for asyncio like `asyncio.sleep`, `asyncio.gather`, etc. If you're unsure — look at the library docs and check if there's an async version.

---

### Concept 3: `async for` — This One Is Subtle

```python
async for chunk in llm.astream(messages):
    token = chunk.content
    yield token
```

Your notes describe this as how the chatbot streams tokens. Let me make sure you understand what's actually happening:

`llm.astream(messages)` returns an **async generator** — something that produces values one at a time, with potentially a wait between each value.

Without streaming, you'd do:
```python
response = await llm.invoke(messages)
# wait 3 seconds
# then get the full text all at once
```

With streaming:
```python
async for chunk in llm.astream(messages):
    # after ~200ms: first chunk arrives ("The")
    # after ~250ms: second chunk arrives (" answer")
    # after ~300ms: third chunk arrives (" is...")
    # each one is yielded immediately to the browser
```

The user sees words appearing after 200ms instead of waiting 3 seconds for the full answer. Same total time. Completely different user experience.

**The `yield` inside the `async for` is the key line.** This is an async generator function — it produces tokens one at a time for FastAPI to forward to the browser. This is exactly what `StreamingResponse` in your chatbot consumes.

---

### `asyncio.Lock` — Don't Memorise This, Understand the Problem It Solves

```python
self._lock = asyncio.Lock()

async def acquire(self):
    async with self._lock:
        # safe zone
```

Your notes say: *"Only ONE request passes at a time."*

Here's the scenario that makes this necessary:

Your rate limiter counts requests. Imagine the count is currently 24 (limit is 25).

- Request A comes in → checks count → sees 24 → OK to proceed
- *Before A increments the count*, Request B comes in → checks count → also sees 24 → also OK to proceed
- Both proceed. Count should be 26 but neither knows that.

This is called a **race condition**. Two things reading and writing shared state with no coordination.

The Lock says: "Only one person can be in this section at a time." Request B has to wait until A finishes the check-and-increment before B even starts checking.

**Why `asyncio.Lock` specifically and not Python's regular `threading.Lock`?** Because your code is async. A regular threading lock blocks the entire thread — which in async code means blocking the event loop and defeating the whole purpose. `asyncio.Lock` is cooperative — it yields control while waiting to acquire, just like everything else in async world.

---

## The Flow Diagram — Let's Read It Properly

```
Browser sends message
      ↓
FastAPI async endpoint
      ↓
await rate_limiter.acquire()    ← waits if at limit
      ↓
_build_context()                ← local, sync, fast
      ↓
async for chunk in llm.astream()← yields tokens
      ↓
SSE stream to browser
```

Notice `_build_context()` has no `await`. Your notes say: *"local, sync, fast."*

This is a deliberate design choice worth understanding. `_build_context()` queries ChromaDB locally — no network, fast, takes maybe 50ms. It's *acceptable* to be sync here because the wait is so short it doesn't matter.

But here's a question I want you to think about: **What happens if `_build_context()` starts taking 500ms because your ChromaDB index grows very large?** Does the answer change? Should it be made async then?

Don't answer now. Keep it in the back of your head. You'll have an opinion on it after Week 2.

---

## Three Things to Actually Do Today

**1. Run this exact code and observe it:**

```python
import asyncio
import time

async def task(name, delay):
    print(f"{name} starting")
    await asyncio.sleep(delay)
    print(f"{name} done")

async def main():
    # Run sequentially
    print("--- Sequential ---")
    start = time.time()
    await task("A", 1)
    await task("B", 1)
    print(f"Time: {time.time()-start:.1f}s")

    # Run concurrently
    print("--- Concurrent ---")
    start = time.time()
    await asyncio.gather(task("A", 1), task("B", 1))
    print(f"Time: {time.time()-start:.1f}s")

asyncio.run(main())
```

Watch the output. Understand *why* sequential takes 2 seconds and concurrent takes 1.

**2. Try to break it — replace `asyncio.sleep` with `time.sleep` inside an async function.** Run `asyncio.gather` with it. Watch what happens. This is the most important experiment of Day 1.

**3. Ask yourself one question before tomorrow:** In the chatbot, what would happen if two users sent messages at *exactly* the same moment? Walk through the flow diagram step by step. Where could they interfere with each other? Where are they isolated?

---

## What You Should Be Able to Say After Today

Not "I learned async" — that's nothing. Specifically:

- Why `time.sleep` in async code is dangerous and when it won't matter
- What `await` actually requires from the thing being awaited
- Why streaming feels faster even when total time is the same
- What problem the Lock solves and why you need the async version
- The difference between concurrent and parallel
