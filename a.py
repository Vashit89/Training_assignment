from __future__ import annotations
import asyncio
import random
import logging
from typing import Iterable, Dict, Any
import aiohttp

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Configuration
CONCURRENCY = 5                 # max concurrent requests
RETRIES = 3
BASE_BACKOFF = 1.0
TIMEOUT = 10  # seconds per request


async def fetch_with_retries(session: aiohttp.ClientSession, url: str, *, retries: int = RETRIES) -> str:
    backoff = BASE_BACKOFF
    for attempt in range(1, retries + 1):
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=TIMEOUT)) as resp:
                resp.raise_for_status()
                return await resp.text()
        except (aiohttp.ClientError, asyncio.TimeoutError):
            if attempt == retries:
                raise
            jitter = random.random() * 0.5
            await asyncio.sleep(backoff + jitter)
            backoff *= 2


async def worker(worker_id: int, queue: asyncio.Queue, session: aiohttp.ClientSession, results: Dict[str, Any]):
    while True:
        url = await queue.get()
        if url is None:
            queue.task_done()
            break
        try:
            text = await fetch_with_retries(session, url)
            results[url] = {"status": "ok", "length": len(text)}
        except Exception as e:
            results[url] = {"status": "error", "error": str(e)}
        finally:
            queue.task_done()


async def scrape_urls(urls: Iterable[str], *, concurrency: int = CONCURRENCY) -> Dict[str, Any]:
    q: asyncio.Queue = asyncio.Queue()
    for u in urls:
        q.put_nowait(u)

    results: Dict[str, Any] = {}

    connector = aiohttp.TCPConnector(limit=0)
    async with aiohttp.ClientSession(connector=connector) as session:
        workers = [asyncio.create_task(worker(i, q, session, results)) for i in range(concurrency)]
        await q.join()
        for _ in workers:
            q.put_nowait(None)
        await asyncio.gather(*workers)

    return results




if __name__ == "__main__":
    import sys

    # Example usage
    sample_urls = [
        "https://httpbin.org/status/200",
        "https://httpbin.org/status/500",
        "https://httpbin.org/delay/2",
        "https://httpbin.org/status/429",
        "https://httpbin.org/status/404",
    ]

    # Merge sample urls to simulate thousands (for local testing reduce the count)
    test_list = sample_urls * 2  # replace with: large_list = your_list_of_thousands

    async def main():
        results = await scrape_urls(test_list, concurrency=CONCURRENCY)
        success = sum(1 for v in results.values() if v["status"] == "ok")
        total = len(results)
        print(f"Done. {success}/{total} succeeded.")
        # print a few results
        for url, result in results.items():
            print(url, result)

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        sys.exit(1)
