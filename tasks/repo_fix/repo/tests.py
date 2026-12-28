import unittest
from inventory import Store, quote
from inventory.store import OutOfStock

class T(unittest.TestCase):
    def test_reserve_is_atomic(self):
        s = Store(); s.receive("a", 5); s.receive("b", 1)
        with self.assertRaises(OutOfStock): s.reserve("o1", {"a": 3, "b": 2})
        self.assertEqual(s.available("a"), 5)
    def test_unsubscribe_during_emit(self):
        s = Store(); seen = []; off = []
        def once(**d): seen.append("once"); off[0]()
        off.append(s.bus.on("received", once)); s.bus.on("received", lambda **d: seen.append("always"))
        s.receive("a", 1); self.assertEqual(seen, ["once", "always"])
    def test_tier_discount(self):
        self.assertEqual(quote({"x": 10}, {"x": 100}), 1140)

if __name__ == "__main__": unittest.main()
