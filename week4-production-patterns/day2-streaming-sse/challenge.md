# Day 4.2 Challenge

Extend the SSE exercise:
1. Add a `/stream/progress` endpoint that streams 0-100% progress with a "task name"
2. Add a `/stream/multi` endpoint that streams from TWO different sources interleaved
3. Add error handling: if something fails mid-stream, send `{"error": "message"}` event
4. Build a tiny HTML UI that shows a progress bar for endpoint 1

Push as `challenge_solution.py` + `challenge.html`
