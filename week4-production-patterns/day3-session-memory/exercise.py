"""Day 4.3 — Session Memory patterns"""
import uuid
from collections import defaultdict
from langchain.schema import HumanMessage, AIMessage, SystemMessage


# SECTION 1: Recreate our session store
sessions: dict[str, list] = defaultdict(list)

def add_exchange(session_id: str, user_msg: str, ai_msg: str):
    sessions[session_id].append(HumanMessage(content=user_msg))
    sessions[session_id].append(AIMessage(content=ai_msg))
    # Cap at 20 messages
    if len(sessions[session_id]) > 20:
        sessions[session_id] = sessions[session_id][-20:]

def get_history(session_id: str) -> list[dict]:
    return [
        {"role": "user" if isinstance(m, HumanMessage) else "assistant",
         "content": m.content}
        for m in sessions[session_id]
    ]

# Simulate a conversation
sid = str(uuid.uuid4())
add_exchange(sid, "My name is Priya.", "Nice to meet you Priya!")
add_exchange(sid, "I love Python.", "Python is a great choice!")
add_exchange(sid, "What is my name?", "Your name is Priya, as you mentioned earlier.")

print("=== Session History ===")
for msg in get_history(sid):
    print(f"  [{msg['role']}]: {msg['content']}")


# SECTION 2: Token budget trimmer
def trim_history(messages: list, max_tokens: int = 500) -> list:
    budget = max_tokens * 4  # chars
    trimmed, total = [], 0
    for msg in reversed(messages):
        if total + len(msg.content) > budget:
            break
        trimmed.insert(0, msg)
        total += len(msg.content)
    return trimmed

# Add many messages
big_session = str(uuid.uuid4())
for i in range(15):
    add_exchange(big_session, f"Message {i}: " + "x" * 50, f"Response {i}: " + "y" * 50)

full = sessions[big_session]
trimmed = trim_history(full, max_tokens=500)
print(f"\n=== History Trimming ===")
print(f"Full: {len(full)} messages")
print(f"Trimmed to budget: {len(trimmed)} messages")
print(f"Kept most recent: {[m.content[:20] for m in trimmed[-2:]]}")


# SECTION 3: Build full message list (like chat_service.py)
def build_messages_for_llm(session_id: str, user_msg: str, system: str, context: str) -> list:
    history = trim_history(sessions[session_id], max_tokens=1500)
    return [
        SystemMessage(content=system.format(context=context)),
        *history,
        HumanMessage(content=user_msg),
    ]

msgs = build_messages_for_llm(
    sid,
    "What do you know about me?",
    "You are helpful. Context: {context}",
    "No documents uploaded."
)
print(f"\n=== Message List for LLM ===")
for m in msgs:
    print(f"  [{type(m).__name__}]: {m.content[:60]}")


# SECTION 4: Session isolation
print("\n=== Session Isolation ===")
sid_a = str(uuid.uuid4())
sid_b = str(uuid.uuid4())
add_exchange(sid_a, "I like cats", "Cats are great!")
add_exchange(sid_b, "I like dogs", "Dogs are loyal!")

print(f"Session A knows about: {sessions[sid_a][0].content}")
print(f"Session B knows about: {sessions[sid_b][0].content}")
print(f"Sessions share no data: {sid_a != sid_b}")
