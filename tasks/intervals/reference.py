from bisect import bisect_left, bisect_right
from operator import itemgetter

START, END = itemgetter(0), itemgetter(1)


class IntervalMap:
    def __init__(self):
        self._ranges = []  # sorted (lo, hi, value) without overlaps

    def set(self, lo, hi, value):
        if lo >= hi:
            raise ValueError("lo must be below hi")
        self._replace(lo, hi, [(lo, hi, value)])

    def delete(self, lo, hi):
        if lo < hi:
            self._replace(lo, hi, [])

    def get(self, x, default=None):
        index = bisect_right(self._ranges, x, key=START) - 1
        if index >= 0:
            _, hi, value = self._ranges[index]
            if x < hi:
                return value
        return default

    def items(self):
        return list(self._ranges)

    def gaps(self, lo, hi):
        gaps, position = [], lo
        for index in range(bisect_right(self._ranges, lo, key=END), len(self._ranges)):
            start, end, _ = self._ranges[index]
            if start >= hi:
                break
            if start > position:
                gaps.append((position, start))
            position = end
        if position < hi:
            gaps.append((position, hi))
        return gaps

    def _replace(self, lo, hi, middle):
        """Put middle in place of [lo, hi), and merge it with its neighbours."""
        first = bisect_left(self._ranges, lo, key=END)
        last = bisect_right(self._ranges, hi, key=START)
        touched = self._ranges[first:last]
        left = [(start, min(end, lo), value) for start, end, value in touched if start < lo]
        right = [(max(start, hi), end, value) for start, end, value in touched if end > hi]
        self._ranges[first:last] = merge([*left, *middle, *right])


def merge(ranges):
    merged = []
    for lo, hi, value in ranges:
        if merged and merged[-1][1] == lo and merged[-1][2] == value:
            merged[-1] = (merged[-1][0], hi, value)
        else:
            merged.append((lo, hi, value))
    return merged
