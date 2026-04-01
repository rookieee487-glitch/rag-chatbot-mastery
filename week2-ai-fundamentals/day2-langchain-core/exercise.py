"""Day 2 — LangChain Core patterns"""
import asyncio, os
from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, AIMessage, SystemMessage


llm = ChatGroq(model="llama-3.3-70b-versatile",
               groq_api_key=os.getenv("GROQ_API_KEY"),
               temperature=0.3, max_tokens=300)


# SECTION 1: Recreate our chat_service conversation builder
def build_messages(system: str, history: list[dict], user_msg: str) -> list:
    """
    Converts dict history to LangChain message objects.
    This is exactly what our chat_service.py does.
    """
    msgs = [SystemMessage(content=system)]
    for turn in history:
        if turn["role"] == "user":
            msgs.append(HumanMessage(content=turn["content"]))
        else:
            msgs.append(AIMessage(content=turn["content"]))
    msgs.append(HumanMessage(content=user_msg))
    return msgs

history = [
    {"role": "user", "content": "My favourite language is Python."},
    {"role": "assistant", "content": "Great choice! Python is very readable."},
]
msgs = build_messages("You are helpful. Be brief.", history, "What did I say my favourite language was?")
r = llm.invoke(msgs)
print(f"Memory test: {r.content}")


# SECTION 2: Token budget trimmer (from chat_service.py)
def trim_history(messages: list, max_tokens: int = 500) -> list:
    budget = max_tokens * 4  # chars estimate
    trimmed = []
    total = 0
    for msg in reversed(messages):
        if total + len(msg.content) > budget:
            break
        trimmed.insert(0, msg)
        total += len(msg.content)
    return trimmed

long_history = [HumanMessage(content="x" * 200) for _ in range(10)]
trimmed = trim_history(long_history, max_tokens=500)
print(f"\nTrimmed: {len(long_history)} → {len(trimmed)} messages")


# SECTION 3: Streaming with token counter
async def stream_with_counter(prompt: str):
    messages = [HumanMessage(content=prompt)]
    tokens = 0
    print(f"\nStreaming response to: {prompt!r}")
    print("Response: ", end="", flush=True)
    async for chunk in llm.astream(messages):
        tokens += 1
        print(chunk.content, end="", flush=True)
    print(f"\n[Streamed in {tokens} chunks]")

asyncio.run(stream_with_counter("Name 3 Python web frameworks in one line."))


# SECTION 4: Provider abstraction demo
def get_llm(provider: str = "groq"):
    if provider == "groq":
        return ChatGroq(model="llama-3.3-70b-versatile",
                        groq_api_key=os.getenv("GROQ_API_KEY"),
                        max_tokens=100)
    # Swap to OpenAI: return ChatOpenAI(model="gpt-4o", api_key=...)
    # Swap to Anthropic: return ChatAnthropic(...)
    raise ValueError(f"Unknown provider: {provider}")

my_llm = get_llm("groq")
r = my_llm.invoke([HumanMessage(content="Say 'hello world' only.")])
print(f"\nProvider test: {r.content!r}")
