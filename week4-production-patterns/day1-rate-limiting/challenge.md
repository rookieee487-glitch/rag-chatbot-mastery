# Day 4.1 Challenge

Extend the RateLimiter:
1. Add a `per_user` mode: track limits per `user_id` separately
2. Add `get_wait_time(user_id)` method that returns seconds until next request is allowed
3. Add exponential backoff: if a user hits the limit 3 times, make them wait 2x longer
4. Write a test that fires 20 concurrent requests and shows which ones waited

Push as `challenge_solution.py`
