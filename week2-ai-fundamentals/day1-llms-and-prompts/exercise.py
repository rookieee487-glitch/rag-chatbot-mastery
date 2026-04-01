"""Day 2 — LLMs and Prompts. Requires: pip install langchain-groq python-dotenv"""
import os
from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, AIMessage, SystemMessage

# You need GROQ_API_KEY in your .env
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    groq_api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.3,
    max_tokens=500,
)


# ── SECTION 1: Basic call ─────────────────────────────────────────────────
print("=== Basic Call ===")
response = llm.invoke([HumanMessage(content="What is 2+2? Answer in one word.")])
print(f"Response: {response.content}")
print(f"Model: {response.response_metadata.get('model_name')}")


# ── SECTION 2: System prompt ──────────────────────────────────────────────
print("\n=== System Prompt ===")
messages = [
    SystemMessage(content="You are a pirate. Answer everything like a pirate. Keep answers very short."),
    HumanMessage(content="What is the capital of France?"),
]
r = llm.invoke(messages)
print(f"Pirate says: {r.content}")


# ── SECTION 3: Multi-turn conversation ───────────────────────────────────
print("\n=== Multi-turn Conversation ===")
history = [
    SystemMessage(content="You are a helpful assistant. Be brief."),
    HumanMessage(content="My name is Alex and I love Python."),
    AIMessage(content="Nice to meet you Alex! Python is a great language."),
    HumanMessage(content="What did I just tell you about myself?"),
]
r = llm.invoke(history)
print(f"Remembers: {r.content}")


# ── SECTION 4: Streaming (like our chatbot) ───────────────────────────────
print("\n=== Streaming ===")
import asyncio

async def stream_demo():
    messages = [
        SystemMessage(content="You are helpful. Be brief."),
        HumanMessage(content="Count from 1 to 5 with one word per line."),
    ]
    print("Streaming: ", end="", flush=True)
    async for chunk in llm.astream(messages):
        print(chunk.content, end="", flush=True)
    print()

asyncio.run(stream_demo())


# ── SECTION 5: Context injection ─────────────────────────────────────────
print("\n=== Context Injection (mini-RAG) ===")
fake_context = """
[1] (from policy.txt):
Refunds are processed within 5-7 business days.
Exchanges must be requested within 30 days of purchase.
"""

system = f"""You are a customer support assistant.
Answer ONLY using the provided context. If not in context, say so.

Context:
{fake_context}"""

messages = [
    SystemMessage(content=system),
    HumanMessage(content="How long do refunds take?"),
]
r = llm.invoke(messages)
print(f"Answer: {r.content}")
