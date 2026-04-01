# Day 2 — Server-Sent Events (SSE) Streaming

## What Is SSE?

SSE (Server-Sent Events) is a one-way push from server to browser over HTTP.
Perfect for streaming AI responses token by token.

Vs WebSocket: SSE is simpler (one direction, HTTP only), WebSocket is bidirectional.
For chat responses, SSE is sufficient.

---

## Server Side (FastAPI)

```python
# From chat.py:
from fastapi.responses import StreamingResponse

async def event_stream():
    # SSE format: each event = "data: <content>\n\n"
    yield 'data: {"session_id": "abc123"}\n\n'

    async for token in chat(session_id, req.message):
        safe = token.replace("\n", "\\n")  # escape newlines in JSON
        yield f'data: {{"token": "{safe}"}}\n\n'

    yield 'data: {"done": true}\n\n'

return StreamingResponse(
    event_stream(),
    media_type="text/event-stream",
    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
)
```

Key rules:
- `media_type="text/event-stream"` — browser knows it's SSE
- `Cache-Control: no-cache` — don't cache streaming data
- Each event ends with `\n\n` (TWO newlines)

---

## Browser Side (JavaScript)

```javascript
// From app.js:
const res = await fetch('/api/chat/stream', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({session_id, message: text}),
});

const reader = res.body.getReader();
const decoder = new TextDecoder();

while (true) {
    const {value, done} = await reader.read();
    if (done) break;

    const lines = decoder.decode(value).split('\n');
    for (const line of lines) {
        if (!line.startsWith('data:')) continue;
        const data = JSON.parse(line.slice(5).trim());

        if (data.token) {
            // Append token to chat bubble
            bubble.textContent += data.token.replace(/\\n/g, '\n');
        }
        if (data.done) {
            // Response complete
        }
    }
}
```

---

## Why Not Return the Full Response?

Option A: Wait for complete response, return JSON
```
User types → 3 seconds of nothing → full answer appears
```

Option B: Stream tokens via SSE
```
User types → words appear after 200ms → feels like live typing
```

Option B feels 10x faster even if total time is the same.
