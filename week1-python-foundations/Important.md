

## 1. Hidden Weaknesses in Your Current Approach

**You're learning components, not systems.** Every exercise runs in isolation — one file, clean state, works perfectly. The chatbot *as a system* has emergent failure modes that none of the individual components will teach you. You won't understand why sessions corrupt each other, why ChromaDB gets slow after 10,000 chunks, or why rate limiting stops working under concurrent load — because you never ran the whole thing under realistic conditions.

**You're trusting the abstraction.** `llm.astream()` hides everything. You don't know what HTTP call it's making, what the retry logic is, whether it reconnects on timeout, or what happens to a half-streamed response if the Groq server drops the connection mid-sentence. LangChain is a leaky abstraction and you will eventually hit what's underneath it — completely unprepared.

**Your mental model of RAG is too clean.** The pipeline you learned is: question → retrieve → answer. Real RAG fails in ways this flow doesn't capture: what happens when the retrieved chunks are *technically relevant but semantically misleading*? The LLM confidently answers from the wrong context. You have no way to detect this, and the user gets a confident wrong answer with no warning.

**You have no intuition for token cost vs quality tradeoff.** You picked `chunk_size=500` and `top_k=4` because I told you to. You don't yet know *why* those numbers, what happens at 200 or 1000, or that the right values depend entirely on your document type. A legal contract needs different settings than a blog post. You'll copy these defaults into your next project and wonder why the answers are bad.

**Your .env is a false sense of security.** You know *how* to load secrets from `.env`. You don't know what happens when you accidentally commit it, when environment variables bleed between processes, or when `pydantic-settings` silently uses a stale cached value after a hot reload.

---

## 2. Where You Will Fail Moving from Learning → Real Project

**The first real document will break your loader.** Your test files are clean UTF-8 text. Real PDFs have scanned pages (no text layer), password protection, tables that become garbage when extracted, footnotes that interrupt paragraph flow, and headers/footers that repeat on every page as context noise. `PyPDFLoader` will load them without error and give you poisoned chunks that silently degrade answer quality.

**You will underestimate state management.** In your exercises, each run starts fresh. In a real app, ChromaDB is persistent, sessions accumulate, the rate limiter resets but your user's patience doesn't. You'll get bug reports you can't reproduce because you can't reconstruct what state the system was in when the failure happened.

**Concurrency will surprise you.** Your rate limiter works perfectly with one user. With five users simultaneously hitting `/api/chat/stream`, all five acquire the lock sequentially — meaning user 5 waits for users 1-4 to complete their LLM calls. That's not a rate limiter protecting an API, that's a queue serialising your entire backend.

**You will ship code that works on your machine and fails in deployment.** The path `./data/vectorstore` works when you run from the project root. It breaks when the process starts from a different working directory, which every deployment environment does differently. You have no absolute path handling, no path validation, no startup checks.

**Your frontend will silently swallow errors.** The JS SSE handler parses JSON from the stream. If the Python backend sends a malformed SSE event (and it will, because you don't sanitise token content — what if the LLM outputs a `"` character?), `JSON.parse` throws, the catch block does nothing, and the user sees a frozen cursor with no error message. You'll think the backend is broken. It isn't.

---

## 3. Five Realistic "Things Will Break" Scenarios

**Scenario 1 — The Confident Wrong Answer.** User uploads two PDFs: Q3 report and Q4 report. Asks "what was our revenue?" MMR retrieves 2 chunks from Q3 and 2 from Q4. The LLM synthesises them into a single coherent answer mixing both years' numbers. Neither the system nor the user notices. This is the most dangerous failure mode in RAG and you currently have zero detection for it.

**Scenario 2 — ChromaDB Silent Corruption.** The server crashes mid-write while indexing a large PDF. On restart, ChromaDB loads in a partially-written state. Some queries return results, some return empty, one specific query causes a segfault in the ONNX runtime. Your logs show nothing useful. You have no checksums, no write verification, no way to tell a good index from a corrupted one without manually re-querying everything.

**Scenario 3 — The Rate Limiter Kills Legitimate Users.** You set `max_rpm=25`. A user uploads a 200-page PDF. Ingestion calls the embedding function 400 times in 30 seconds — but wait, your rate limiter only guards LLM calls, not embedding calls. However, your ingestion blocks the event loop because `DefaultEmbeddingFunction` is synchronous and you're calling it from an async endpoint with no `run_in_executor`. Every other request to your server freezes for 45 seconds. No error, just silence.

**Scenario 4 — Session Bleed.** Two users share the same `session_id` by coincidence (client-side UUID collision is rare but not impossible, and browsers sometimes re-send stale session IDs from localStorage). User B now sees User A's document context in their answers. No error thrown, no log entry, just a support ticket saying "the chatbot is answering questions about someone else's documents."

**Scenario 5 — The Embedding Dimension Mismatch.** You index 500 documents with `all-MiniLM-L6-v2` (384 dimensions). Six months later you upgrade ChromaDB and the `DefaultEmbeddingFunction` silently switches to a different default model (512 dimensions). The existing collection has 384-dim vectors. Queries now fail with a cryptic dimension mismatch error deep in C++ code. Your 500-document index is unreadable without re-embedding everything. You have no record of which model was used.

---

## 4. Bugs You Will Struggle to Debug at First

**The async-sync boundary bug.** You'll call a synchronous function from inside an `async def` that does I/O (like reading a large file or calling the embedding function). The event loop doesn't freeze immediately — it only freezes under load. Single-user testing always passes. You'll spend days thinking it's a race condition before realising there's no `await` where there should be.

**The LangChain version incompatibility bug.** LangChain breaks its API constantly between minor versions. One of your imports will stop working silently — it won't raise an `ImportError`, it'll import a deprecated class that behaves *slightly* differently. The symptom will be wrong answers or truncated responses, not an exception. You'll debug the AI behaviour for hours before checking the library version.

**The JSON serialisation bug in SSE.** The LLM generates a response containing a backslash or a Unicode control character. Your `token.replace("\n", "\\n")` doesn't sanitise all edge cases. The browser receives a broken JSON event, `JSON.parse` fails, and the streaming stops silently mid-response. The bug only triggers on certain inputs, so it's nearly impossible to reproduce in a test.

**The ChromaDB collection name collision.** You hardcoded `collection_name="personal_docs"`. You run two instances of the chatbot pointing at different vectorstore directories but the same ChromaDB process. Both write to the same collection. Documents from project A appear in project B's answers. No error, no warning — ChromaDB collections are process-global by default.

**The pydantic-settings cache bug.** `settings = Settings()` runs at import time. If you change the `.env` file and trigger a hot-reload, some modules reload and some don't. You get a system where half the code uses old settings and half uses new settings. Adding a print to check settings shows the right value. The bug disappears when you look at it.

---

## 5. Habits to Build So You Don't Stay at Tutorial Level

**Deliberately break what you just built.** After every exercise, spend 10 minutes trying to make it fail. Send a 10MB file. Send no file. Send concurrent requests. Kill the server mid-stream. If you can't break it, you don't understand its limits. This is not optional — it's the difference between someone who wrote the code and someone who *understands* the code.

**Read the source, not just the docs.** When something doesn't work, open the actual LangChain/ChromaDB source code on GitHub. The docs describe happy paths. The source shows you what error conditions exist, what exceptions are swallowed, and what assumptions the library makes about your input. You should be able to find the function that does the actual embedding in ChromaDB's source within 5 minutes of looking.

**Write the question before the code.** Before starting any exercise: write one sentence describing exactly what this code must do and one sentence describing how you'd know it's broken. If you can't write the second sentence, you don't understand what you're building well enough to build it.

**Keep a personal failure log.** A private file where you write every bug that took you more than 30 minutes to fix. Date, symptom, actual cause, what you tried that didn't work. In 3 months this file is more valuable than any tutorial. It's a map of your own blind spots.

**Time-box debugging strictly.** Give yourself 25 minutes on a bug. If you haven't found it, stop and describe the problem in writing as precisely as possible — what you expected, what happened, what you've ruled out. This act of precise description will either surface the answer or give you something concrete to search for. Engineers who can't write a precise bug description stay stuck forever.

---

## 6. What to Do Differently from Day 1 to Think Like an Engineer

**Treat every exercise as a production system, not a script.** That means: what happens if the input is malformed? What happens if the dependency is unavailable? What happens if this runs for 10 hours straight? You don't need to handle all these cases, but you need to *ask the question* every time.

**Own your dependencies.** For every library you use, know: what version am I on, what does the next version break, and what happens to my code if this library is abandoned? This isn't paranoia — LangChain has broken every project I've seen more than once.

**Stop reading error messages, start reading stack traces.** The error message tells you what failed. The stack trace tells you *why*. Every time you hit an exception, find the line in your code that triggered it and ask: what assumption did I make here that turned out to be wrong?

**Make your system observable from day 1.** Even just `print(f"[{time.time()}] ingest_file: {filepath}, chunks={n}")` everywhere important. The gap between "something is wrong" and "I know exactly what's wrong" is entirely determined by how much your system tells you about itself.

**Question every default.** `temperature=0.3`. Why not 0.1? Why not 0.5? `chunk_size=500`. Why? `top_k=4`. Why not 8? `max_tokens=2000`. What happens at 500? Every number in your codebase should have a reason you can state in one sentence, or it's a liability you don't understand.

---

## 7. The Important Skill You'll Still Be Missing

**Evaluation.**

After four weeks you'll be able to build a RAG system. You will have no systematic way to know if it's good.

Right now your definition of "it works" is: I asked a question, I got an answer that seemed right. That's not evaluation. That's wishful thinking.

You won't know how to measure retrieval quality — whether the 4 chunks you retrieved were actually the right 4 chunks, or just 4 chunks that contained the keywords. You won't know how to measure answer faithfulness — whether the LLM actually used the retrieved context or generated from its training data. You won't know how to detect regression — whether a change you made to chunk size or retrieval strategy made answers better or worse across a range of queries.

This is the hardest skill in applied AI and it's almost never taught in tutorials. Every tutorial ends at "the demo works." Real work starts there. If you build five different RAG systems without learning to evaluate them systematically, you'll have five projects that "kind of work" and no way to make any of them reliably good — or to explain to anyone else why one is better than another.