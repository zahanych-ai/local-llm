import random
import unittest

from solution import IntervalMap

MISSING = object()
POINTS = range(-1, 76)


def ranges(points):
    """Join neighbouring (point, value) pairs with equal values into (lo, hi, value)."""
    joined = []
    for point, value in points:
        if joined and joined[-1][1] == point and joined[-1][2] == value:
            joined[-1] = (joined[-1][0], point + 1, value)
        else:
            joined.append((point, point + 1, value))
    return joined


class IntervalMapTest(unittest.TestCase):
    def test_against_a_plain_dict(self):
        for seed in range(150):
            with self.subTest(seed=seed):
                self.compare_random_changes(random.Random(seed))

    def compare_random_changes(self, rng):
        intervals, expected = IntervalMap(), {}
        for _ in range(40):
            lo = rng.randrange(0, 60)
            hi = lo + rng.randrange(1, 15)
            value = rng.choice([None, 1, 2, "a"])
            if rng.random() < 0.7:
                intervals.set(lo, hi, value)
                expected.update(dict.fromkeys(range(lo, hi), value))
            else:
                intervals.delete(lo, hi)
                for point in range(lo, hi):
                    expected.pop(point, None)

            self.assertEqual(
                [intervals.get(point, MISSING) for point in POINTS],
                [expected.get(point, MISSING) for point in POINTS],
            )
            items = [tuple(item) for item in intervals.items()]
            self.assertEqual(items, ranges(sorted(expected.items(), key=lambda item: item[0])))
            gaps = ranges((point, None) for point in range(5, 50) if point not in expected)
            self.assertEqual([tuple(gap) for gap in intervals.gaps(5, 50)], [g[:2] for g in gaps])

    def test_rejects_an_empty_range(self):
        with self.assertRaises(ValueError):
            IntervalMap().set(3, 3, 1)


unittest.main()
