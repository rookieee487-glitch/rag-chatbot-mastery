# Day 5 — Week 1 Mini Project

## Build: Note-Taking API with File Upload

Build a complete FastAPI server that:
1. Accepts `.txt` file uploads and stores them
2. Lists all uploaded notes
3. Searches note content
4. Streams a "summary" (fake, just echo) via SSE
5. Has a dead-simple HTML frontend that uses all the above

### Folder Structure You'll Create
```
note-api/
├── main.py
├── models.py      (Pydantic models)
├── config.py      (pydantic-settings, reads .env)
├── .env
└── frontend/
    └── index.html
```

### What to Implement
- `POST /notes/upload` — UploadFile → save + store metadata
- `GET /notes` — list all notes with metadata
- `GET /notes/{id}` — get single note content
- `GET /notes/search?q=keyword` — search content
- `POST /notes/{id}/summarise` — StreamingResponse SSE fake summary
- `DELETE /notes/{id}` — remove note

### Checklist
- [ ] Settings loaded from .env using pydantic-settings
- [ ] All endpoints use async def
- [ ] File size validation (reject > 1MB)
- [ ] 404 returned for missing note IDs
- [ ] HTML frontend can upload and display notes

This is your Week 1 capstone. Push to your repo under `week1-python-foundations/day5-project/`.
