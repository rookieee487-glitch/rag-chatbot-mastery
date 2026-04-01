# Day 2 — LangChain Core

## What Is LangChain?

LangChain is a framework that provides:
1. **Unified interfaces** — swap OpenAI for Groq with one line change
2. **Document handling** — load, split, embed, retrieve
3. **Memory** — conversation history management
4. **Chains** — pipe operations together

Our chatbot uses LangChain for LLM access, document processing, and vector retrieval.

---

## How We Use It in llm.py

```python
# app/core/llm.py
from langchain_groq import ChatGroq

def get_llm(max_tokens=None):
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        groq_api_key=settings.groq_api_key,
        max_tokens=2000,
        temperature=0.3,
    )
```

### Why a factory function instead of a global?
Each request creates a fresh LLM instance. This prevents state leaking between sessions.
(In practice, ChatGroq is stateless, but it's good habit.)

---

## Message Schema

```python
from langchain.schema import HumanMessage, AIMessage, SystemMessage

# These are data classes with a .content attribute
msg = HumanMessage(content="Hello")
print(msg.content)   # "Hello"
print(msg.type)      # "human"
```

---

## .invoke() vs .astream()

```python
llm = ChatGroq(...)

# Sync — waits for complete response
response = llm.invoke([HumanMessage(content="hi")])
print(response.content)

# Async streaming — yields chunks as they arrive
async for chunk in llm.astream([HumanMessage(content="hi")]):
    print(chunk.content, end="")   # each chunk is a partial response
```

We ALWAYS use `.astream()` in our chatbot because:
- User sees words appearing in real-time (feels fast)
- First token arrives in ~200ms even if full response takes 3s

---

## LangChain Provider Swap

```python
# From Groq:
from langchain_groq import ChatGroq
llm = ChatGroq(model="llama-3.3-70b-versatile", groq_api_key=key)

# To OpenAI (same interface!):
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4o", api_key=key)

# To Anthropic:
from langchain_anthropic import ChatAnthropic
llm = ChatAnthropic(model="claude-3-5-sonnet-20241022", api_key=key)

# ALL have .invoke() and .astream() — code stays the same
```
