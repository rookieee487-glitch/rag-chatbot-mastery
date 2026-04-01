# Day 4.3 Challenge

Upgrade session memory:
1. Add session expiry — sessions older than 30 minutes are automatically cleared
2. Add `session_summary(session_id)` — returns a one-paragraph summary of the conversation so far
3. Implement a `load_session(session_id, filepath)` and `save_session(session_id, filepath)` 
   that serialise/deserialise session history to/from a JSON file

Push as `challenge_solution.py`
