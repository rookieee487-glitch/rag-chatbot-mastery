# Day 4 — FastAPI Advanced (Streaming + File Uploads)

## Part 1: StreamingResponse + SSE

Server-Sent Events (SSE) is how our chatbot streams tokens to the browser.

```python
# From chat.py:
from fastapi.responses import StreamingResponse

@router.post("/stream")
async def stream_chat(req: ChatRequest):

    async def event_stream():
        # Each yield sends one SSE event to the browser
        yield 'data: {"session_id": "abc"}\n\n'

        async for token in chat(session_id, req.message):
            safe = token.replace("\n", "\\n")
            yield f'data: {{"token": "{safe"}}\n\n'

        yield 'data: {"done": true}\n\n'

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",   # ← tells browser this is SSE
        headers={"Cache-Control": "no-cache"},
    )
```

SSE format rules:
- Each event: `data: <json>\n\n`  (two newlines at end)
- Browser's EventSource API reads these automatically

---

## Part 2: File Uploads

```python
# From documents.py:
from fastapi import File, UploadFile

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    # file.filename → original filename
    # file.content_type → MIME type
    
    content = await file.read()   # reads entire file into memory
    # OR: await file.write(dest)  # streams to disk
    
    # Save to disk:
    with open(f"uploads/{file.filename}", "wb") as f:
        f.write(content)
```

---

## Part 3: HTTPException

```python
from fastapi import HTTPException

@router.delete("/{file_id}")
async def delete_document(file_id: str):
    success = delete_file_from_store(file_id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail="File not found in store"
        )
    return {"deleted": True}
```

Common codes: 400 (bad request), 404 (not found), 413 (too large), 500 (server error)

---

## Part 4: Background Tasks

For heavy operations like document ingestion, you can run them in the background:

```python
from fastapi import BackgroundTasks

@router.post("/upload")
async def upload(file: UploadFile, background_tasks: BackgroundTasks):
    # Save file immediately
    # Process in background (don't block the response)
    background_tasks.add_task(ingest_file, filepath)
    return {"status": "processing"}   # returns instantly
```
