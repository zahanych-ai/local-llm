import unittest

from inventory import Store, quote


class HiddenTests(unittest.TestCase):
    def test_history_is_not_shared(self):
        Store().receive("a", 1)
        self.assertEqual(Store().history, [])

    def test_cancel(self):
        store, cancelled = Store(), []
        store.bus.on("cancelled", lambda order_id: cancelled.append(order_id))
        store.receive("a", 5)
        store.reserve("order", {"a": 3})
        store.cancel("order")
        self.assertEqual(store.available("a"), 5)
        self.assertEqual(cancelled, ["order"])
        self.assertEqual(store.history[-1], ("cancel", "order"))
        with self.assertRaises(KeyError):
            store.cancel("order")
        store.reserve("order", {"a": 5})
        self.assertEqual(store.available("a"), 0)

    def test_rounds_half_up(self):
        self.assertEqual(quote({"x": 10}, {"x": 1}, "0"), 10)
        self.assertEqual(quote({"x": 100}, {"x": 1}, "0"), 88)
        self.assertEqual(quote({"x": 1}, {"x": 5}, "0.10"), 6)
        self.assertEqual(quote({"x": 1}, {"x": 45}, "0.10"), 50)
