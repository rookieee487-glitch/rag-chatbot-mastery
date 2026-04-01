# Day 2 Challenge

Create a `Settings` class for a hypothetical chatbot with these fields:
- `api_key: str` — required, from env `MY_API_KEY`
- `model_name: str` — default `"gpt-4o"`, from `MODEL_NAME`
- `temperature: float` — default `0.7`, must be between 0.0 and 1.0
- `max_history: int` — default `10`, from `MAX_HISTORY`

Validate that `temperature` is in range using a `@validator`.
Write a test that shows what happens when you set `temperature=2.0`.

Push as `challenge_solution.py`
