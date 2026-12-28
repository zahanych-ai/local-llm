import asyncio
import unittest

from solution import run_pool


class RunPoolTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.cleaned_up = 0

    async def slow(self):
        try:
            await asyncio.sleep(5)
        finally:
            await asyncio.sleep(0.02)
            self.cleaned_up += 1

    async def test_order_and_limit(self):
        running = peak = 0
        running_when_pulled = []

        def job(number):
            async def run():
                nonlocal running, peak
                running += 1
                peak = max(peak, running)
                try:
                    await asyncio.sleep(0.01 * (8 - number) / 4)
                    return number
                finally:
                    running -= 1

            return run

        def jobs():
            for number in range(8):
                running_when_pulled.append(running)
                yield job(number)

        self.assertEqual(await run_pool(jobs(), 3), list(range(8)))
        self.assertEqual(peak, 3)
        self.assertLess(max(running_when_pulled), 3)

    async def test_retries(self):
        attempts = 0

        async def fails_twice():
            nonlocal attempts
            attempts += 1
            if attempts < 3:
                raise KeyError(attempts)
            return "ok"

        self.assertEqual(await run_pool([fails_twice], 1, retries=2), ["ok"])

    async def test_failure_cancels_the_rest(self):
        started = []

        async def fails():
            await asyncio.sleep(0.01)
            raise RuntimeError("x")

        async def never():
            started.append(1)

        with self.assertRaises(RuntimeError):
            await run_pool([self.slow, fails, never], 2)
        self.assertEqual(self.cleaned_up, 1)
        self.assertFalse(started)

    async def test_timeout(self):
        with self.assertRaises(TimeoutError):
            await run_pool([lambda: asyncio.sleep(5)], 1, timeout=0.02, retries=1)

    async def test_cancelled_by_the_caller(self):
        pool = asyncio.create_task(run_pool([self.slow, self.slow], 2))
        await asyncio.sleep(0.02)
        pool.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await pool
        self.assertEqual(self.cleaned_up, 2)

    async def test_edge_cases(self):
        self.assertEqual(await run_pool([], 2), [])
        with self.assertRaises(ValueError):
            await run_pool([], 0)


unittest.main()
