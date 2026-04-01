"""Day 4 — FastAPI Advanced: Streaming + File Upload"""
import os
import asyncio
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="FastAPI Advanced")
UPLOAD_DIR = "uploads_demo"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ── STREAMING ─────────────────────────────────────────────────────────────

class PromptRequest(BaseModel):
    text: str

async def fake_ai_stream(text: str):
    """Simulates token-by-token LLM streaming."""
    response = f"You said: {text}. Here is my response word by word."
    for word in response.split():
        await asyncio.sleep(0.1)
        yield word + " "

@app.post("/chat/stream")
async def stream_chat(req: PromptRequest):
    async def event_stream():
        async for token in fake_ai_stream(req.text):
            clean = token.replace("\n", "\\n").replace('"', '\\"')
            yield f'data: {{"token": "{clean}"}}\n\n'
        yield 'data: {"done": true}\n\n'

    return StreamingResponse(event_stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache"})


# ── FILE UPLOAD ────────────────────────────────────────────────────────────

uploaded_files: dict[str, dict] = {}

def process_file_background(filename: str, filepath: str):
    """Simulates heavy processing (like our document ingestion)."""
    import time
    time.sleep(2)  # simulate work
    file_size = os.path.getsize(filepath)
    uploaded_files[filename]["status"] = "processed"
    uploaded_files[filename]["size"] = file_size
    print(f"Background: processed {filename}")

@app.post("/upload")
async def upload_file(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    allowed = {".txt", ".pdf", ".md"}
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed:
        raise HTTPException(400, f"Extension {ext} not allowed. Use: {allowed}")

    content = await file.read()
    if len(content) > 5 * 1024 * 1024:  # 5MB limit
        raise HTTPException(413, "File too large (max 5MB)")

    filepath = os.path.join(UPLOAD_DIR, file.filename)
    with open(filepath, "wb") as f:
        f.write(content)

    uploaded_files[file.filename] = {"status": "queued", "size": None}
    background_tasks.add_task(process_file_background, file.filename, filepath)

    return {"filename": file.filename, "status": "queued", "bytes": len(content)}

@app.get("/files")
async def list_files():
    return {"files": uploaded_files}

@app.delete("/files/{filename}")
async def delete_file(filename: str):
    if filename not in uploaded_files:
        raise HTTPException(404, f"File {filename!r} not found")
    filepath = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(filepath):
        os.remove(filepath)
    del uploaded_files[filename]
    return {"deleted": True}


if __name__ == "__main__":
    uvicorn.run("exercise:app", reload=True)
    # Test streaming: POST /chat/stream with {"text": "hello"}
    # Test upload: POST /upload with a .txt file
