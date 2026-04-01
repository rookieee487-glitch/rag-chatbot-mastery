"""Day 4.2 — SSE Streaming server. Run: uvicorn exercise:app --reload then open index.html"""
import asyncio
from fastapi import FastAPI
from fastapi.responses import StreamingResponse, HTMLResponse
from pydantic import BaseModel

app = FastAPI()

WORDS = "The quick brown fox jumps over the lazy dog and then runs away into the forest".split()


# SECTION 1: Simple SSE number stream
@app.get("/stream/numbers")
async def stream_numbers():
    async def gen():
        for i in range(1, 11):
            await asyncio.sleep(0.3)
            yield f"data: {i}\n\n"
        yield "data: done\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache"})


# SECTION 2: Token streaming (like our chatbot)
class PromptReq(BaseModel):
    text: str

@app.post("/stream/chat")
async def stream_chat(req: PromptReq):
    async def gen():
        response = f"You said: {req.text}. " + " ".join(WORDS)
        for word in response.split():
            await asyncio.sleep(0.08)
            safe = word.replace('"', '\\"\')
            yield f'data: {{"token": "{safe} "}}\n\n'
        yield 'data: {"done": true}\n\n'
    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache"})


# SECTION 3: Test HTML page
@app.get("/", response_class=HTMLResponse)
async def index():
    return """
<html><body style="font-family:monospace;padding:20px;background:#1a1a2e;color:#eee">
<h2>SSE Streaming Test</h2>
<div id="numbers"></div>
<hr>
<input id="msg" placeholder="Type something" style="width:300px;padding:8px">
<button onclick="sendChat()">Stream Chat</button>
<div id="chat" style="margin-top:10px;white-space:pre-wrap"></div>
<script>
async function loadNumbers() {
    const res = await fetch('/stream/numbers');
    const reader = res.body.getReader();
    while (true) {
        const {value, done} = await reader.read();
        if (done) break;
        const lines = new TextDecoder().decode(value).split('\n');
        for (const l of lines) {
            if (l.startsWith('data: ')) {
                const d = l.slice(6);
                document.getElementById('numbers').textContent += d === 'done' ? ' ✓' : d + ' ';
            }
        }
    }
}
async function sendChat() {
    const text = document.getElementById('msg').value;
    document.getElementById('chat').textContent = '';
    const res = await fetch('/stream/chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({text})
    });
    const reader = res.body.getReader();
    while (true) {
        const {value, done} = await reader.read();
        if (done) break;
        const lines = new TextDecoder().decode(value).split('\n');
        for (const l of lines) {
            if (!l.startsWith('data:')) continue;
            const data = JSON.parse(l.slice(5));
            if (data.token) document.getElementById('chat').textContent += data.token;
        }
    }
}
loadNumbers();
</script>
</body></html>
"""
