# Day 4 — Frontend Integration

## How the HTML/JS Connects to the Python Backend

Our frontend is pure HTML + CSS + JavaScript — no React, no build step.
FastAPI serves it directly.

---

## Connecting to the SSE Stream

```javascript
// From app.js — the main chat function:
async function sendMessage() {
    const res = await fetch('/api/chat/stream', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({session_id: state.sessionId, message: text}),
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

            if (data.session_id)  state.sessionId = data.session_id;
            if (data.token)       appendToken(data.token);
            if (data.done)        onComplete();
            if (data.error)       showError(data.error);
        }
    }
}
```

---

## Voice Input — Web Speech API

```javascript
function setupVoice() {
    const rec = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    rec.continuous = false;
    rec.interimResults = true;

    rec.onresult = (e) => {
        const transcript = Array.from(e.results).map(r => r[0].transcript).join('');
        messageInput.value = transcript;   // fill input box
        if (e.results[e.results.length-1].isFinal) {
            sendMessage();   // auto-send when speech ends
        }
    };
    return rec;
}

function speak(text) {
    const utter = new SpeechSynthesisUtterance(text.substring(0, 500));
    window.speechSynthesis.speak(utter);
}
```

---

## Drag-and-Drop File Upload

```javascript
uploadZone.addEventListener('dragover', e => {
    e.preventDefault();   // MUST prevent default to allow drop
    uploadZone.classList.add('dragging');
});

uploadZone.addEventListener('drop', e => {
    e.preventDefault();
    const files = [...e.dataTransfer.files];
    files.forEach(uploadFile);
});

async function uploadFile(file) {
    const form = new FormData();
    form.append('file', file);   // matches FastAPI's UploadFile parameter name

    const res = await fetch('/api/documents/upload', {
        method: 'POST',
        body: form,   // NO Content-Type header — let browser set multipart boundary
    });
    const data = await res.json();
    if (res.ok) showSuccess(data);
}
```

---

## Rate Status Polling

```javascript
// Poll every 8 seconds to update the status indicator
async function pollRateStatus() {
    const res = await fetch('/api/chat/status');
    const data = await res.json();
    const pct = data.requests_this_minute / data.max_per_minute;
    dot.className = pct > 0.7 ? 'rate-dot warn' : 'rate-dot';
    text.textContent = `${data.requests_this_minute}/${data.max_per_minute} rpm`;
}
setInterval(pollRateStatus, 8000);
```
