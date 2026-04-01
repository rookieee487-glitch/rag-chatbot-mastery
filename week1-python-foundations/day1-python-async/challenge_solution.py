import asyncio
import time

async def task(name, delay):
    print(f"{name} starting")
    await asyncio.sleep(delay)
    print(f"{name} done")

async def main():
    # Run sequentially
    print("--- Sequential ---")
    start = time.time()
    await task("A", 1)
    await task("B", 1)
    print(f"Time: {time.time()-start:.1f}s")

    # Run concurrently
    print("--- Concurrent ---")
    start = time.time()
    await asyncio.gather(task("A", 1), task("B", 1))
    print(f"Time: {time.time()-start:.1f}s")

asyncio.run(main())