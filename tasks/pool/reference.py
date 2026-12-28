import asyncio


async def run_pool(factories, limit, *, retries=0, timeout=None):
    if limit < 1:
        raise ValueError("limit must be at least 1")

    async def attempt(factory):
        for attempts_left in range(retries, -1, -1):
            try:
                return await asyncio.wait_for(factory(), timeout)
            except Exception:
                if not attempts_left:
                    raise

    pending = iter(factories)
    tasks, running = [], set()
    try:
        while True:
            while len(running) < limit and (factory := next(pending, None)):
                task = asyncio.create_task(attempt(factory))
                tasks.append(task)
                running.add(task)
                await asyncio.sleep(0)  # let it start before pulling the next one
            if not running:
                return [task.result() for task in tasks]
            finished, running = await asyncio.wait(running, return_when=asyncio.FIRST_COMPLETED)
            for task in finished:
                task.result()  # raises if the item failed
    finally:
        for task in running:
            task.cancel()
        await asyncio.gather(*running, return_exceptions=True)
