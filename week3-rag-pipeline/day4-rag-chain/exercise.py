"""Day 3.4 — Full RAG Chain from scratch"""
import asyncio, os, shutil
from collections import defaultdict
from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, AIMessage, SystemMessage, Document
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from langchain_core.embeddings import Embeddings
from typing import List, AsyncGenerator

# --- Setup ---
class LocalEmbeddings(Embeddings):
    def __init__(self): self._fn = DefaultEmbeddingFunction()
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [[float(x) for x in v] for v in self._fn(texts)]
    def embed_query(self, text: str) -> List[float]:
        return [float(x) for x in self._fn([text])[0]]

DB_PATH = "./rag_chain_demo"
if os.path.exists(DB_PATH): shutil.rmtree(DB_PATH)
vs = Chroma(persist_directory=DB_PATH, embedding_function=LocalEmbeddings(), collection_name="docs")
llm = ChatGroq(model="llama-3.3-70b-versatile", groq_api_key=os.getenv("GROQ_API_KEY"),
               temperature=0.3, max_tokens=300)

SYSTEM = """You are a helpful assistant. Answer from the context below.
If the context doesn't contain the answer, say so clearly.

Context:
{context}"""

sessions = defaultdict(list)


# --- Index some knowledge ---
texts = [
    "Our return policy allows 30 days from purchase for full refund.",
    "Exchanges are only available for items in original packaging.",
    "Refunds are processed within 5-7 business days to original payment method.",
    "For damaged items, contact support@example.com with photos within 48 hours.",
    "Subscription plans: Basic $9/mo, Pro $29/mo, Enterprise $99/mo.",
    "All plans include 14-day free trial. No credit card required for trial.",
]
docs = [Document(page_content=t, metadata={"source": "company_docs"}) for t in texts]
vs.add_documents(docs)
print(f"Indexed {len(docs)} knowledge chunks")


# --- RAG functions ---
def build_context(query: str) -> str:
    retriever = vs.as_retriever(search_type="mmr", search_kwargs={"k": 3, "fetch_k": 6})
    docs = retriever.invoke(query)
    return "\n".join(f"- {d.page_content}" for d in docs)

def trim_history(msgs: list, max_chars: int = 2000) -> list:
    trimmed, total = [], 0
    for msg in reversed(msgs):
        if total + len(msg.content) > max_chars: break
        trimmed.insert(0, msg)
        total += len(msg.content)
    return trimmed

async def chat(session_id: str, user_msg: str) -> AsyncGenerator[str, None]:
    context = build_context(user_msg)
    history = trim_history(sessions[session_id])
    messages = [
        SystemMessage(content=SYSTEM.format(context=context)),
        *history,
        HumanMessage(content=user_msg),
    ]
    full = ""
    async for chunk in llm.astream(messages):
        full += chunk.content
        yield chunk.content
    sessions[session_id].extend([HumanMessage(content=user_msg), AIMessage(content=full)])


# --- Demo ---
async def main():
    sid = "demo-session"
    questions = [
        "What is your return policy?",
        "How much does the Pro plan cost?",
        "What did you tell me about returns?",   # tests memory
    ]
    for q in questions:
        print(f"\nQ: {q}")
        print("A: ", end="", flush=True)
        async for token in chat(sid, q):
            print(token, end="", flush=True)
        print()

    shutil.rmtree(DB_PATH)

asyncio.run(main())
