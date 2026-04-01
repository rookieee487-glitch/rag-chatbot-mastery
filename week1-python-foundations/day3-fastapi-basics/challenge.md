# Day 3 Challenge

Add these endpoints to `exercise.py`:

1. `GET /sessions` — list all session IDs and their message counts
2. `GET /session/{id}/messages/{index}` — get a single message by index, 404 if out of range
3. `PUT /session/{id}/messages/{index}` — update a message content by index

Test all endpoints at http://localhost:8000/docs (Swagger UI is automatic!)
