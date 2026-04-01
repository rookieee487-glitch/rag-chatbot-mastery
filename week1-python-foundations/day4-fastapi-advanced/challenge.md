# Day 4 Challenge

Extend the exercise to support:
1. Upload progress tracking — `GET /files/{filename}/status` returns `queued | processing | done | failed`
2. File content preview — `GET /files/{filename}/preview` returns first 500 chars
3. Stream a countdown — `GET /countdown/{n}` streams numbers from n to 0 via SSE, 1 per second

Push as `challenge_solution.py`
