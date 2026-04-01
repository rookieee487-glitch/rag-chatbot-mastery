# Day 3.1 Challenge

Create a `DocumentLoader` class that:
1. Auto-detects file type and uses the right loader
2. Adds file hash, filename, load timestamp to metadata
3. Reports stats: file size, page count (if PDF), character count
4. Handles encoding errors gracefully (try utf-8, fallback to latin-1)

Test it on at least one real PDF and one TXT file you have.

Push as `challenge_solution.py`
