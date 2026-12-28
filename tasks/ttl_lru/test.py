import unittest

from solution import TTLCache


class TTLCacheTest(unittest.TestCase):
    def setUp(self):
        self.now = 0.0

    def cache(self, capacity, ttl):
        return TTLCache(capacity, ttl, lambda: self.now)

    def assert_stats(self, cache, **expected):
        stats = cache.stats()
        self.assertEqual({name: stats[name] for name in expected}, expected)

    def test_evicts_the_least_recently_used(self):
        cache = self.cache(2, 10)
        cache.put("a", 1)
        cache.put("b", 2)
        self.assertEqual(cache.get("a"), 1)
        cache.put("c", 3)
        self.assertIsNone(cache.get("b"))
        self.assertEqual((cache.get("a"), cache.get("c")), (1, 3))
        self.assert_stats(cache, hits=3, misses=1, evictions=1, expirations=0)

    def test_expired_entries(self):
        cache = self.cache(2, 10)
        cache.put("a", 1)
        cache.put("c", 3)
        self.now = 10.0
        self.assertEqual(len(cache), 0)
        self.assert_stats(cache, expirations=0)  # len() only counts, it removes nothing
        self.assertEqual(cache.get("a", "default"), "default")
        self.assert_stats(cache, expirations=1, misses=1)

    def test_removes_expired_entries_before_evicting(self):
        cache = self.cache(3, 10)
        cache.put("old", 1)
        cache.put("short", 2, ttl=1)
        cache.put("short too", 3, ttl=1)
        self.now = 1.0
        cache.put("new", 4)
        self.assertEqual(cache.get("old"), 1)
        self.assert_stats(cache, evictions=0, expirations=2)

    def test_put_makes_an_entry_recent(self):
        cache = self.cache(2, 10)
        cache.put("y", 2)
        cache.put("z", 3)
        self.assertEqual(len(cache), 2)
        cache.put("y", 5)
        cache.put("w", 1)
        self.assertIsNone(cache.get("z"))
        self.assertEqual(cache.get("y"), 5)

    def test_none_is_a_value(self):
        cache = self.cache(1, 5)
        cache.put("k", None)
        self.assertIsNone(cache.get("k", "default"))
        self.assert_stats(cache, hits=1)


unittest.main()
