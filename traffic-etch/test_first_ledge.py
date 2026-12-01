import itertools
from collections import Counter
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from first_ledge import EXAMPLE, counts, first_ledge, render


def simulated_tick(state, n):
    mask = (1 << n) - 1
    for t in range(n):
        ahead = (state >> 1) | ((state & 1) << (n-1))
        blocked = state & ahead
        if not blocked:
            return t
        moving = state ^ blocked
        state = blocked | ((moving << 1) & mask) | (moving >> (n-1))
    raise AssertionError('road did not clear')


def with_space(state, p):
    lower = (1 << (p+1)) - 1
    return (state & lower) | ((state & ~lower) << 1)


class FirstLedgeTests(unittest.TestCase):
    def test_formula_and_every_gap_against_occupancy(self):
        for k in range(2, 9):
            n = 2*k
            observed = Counter()
            for cars in itertools.combinations(range(n), k):
                state = sum(1 << p for p in cars)
                if simulated_tick(state, n) != k-1:
                    continue
                heights = [cars[i]-2*i for i in range(k)]
                root = heights.index(min(heights))
                walk = cars[root:] + tuple(p+n for p in cars[:root+1])
                gaps = tuple(b-a-1 for a, b in zip(walk, walk[1:]))
                _, j = first_ledge(gaps)
                actual = [simulated_tick(with_space(state, p % n), n+1) < k-1
                          for p in walk[:-1]]
                self.assertEqual(actual, [i >= j for i in range(k)], cars)
                observed[sum(actual)] += 1
            self.assertEqual(observed, dict(enumerate(counts(k), 1)))
            self.assertEqual(counts(k), counts(k)[::-1])

    def test_saved_plate(self):
        saved = Path(__file__).with_name('first-ledge.svg').read_text(encoding='utf-8')
        self.assertEqual(saved, render())
        root = ET.fromstring(saved)
        state, p = 0, 0
        for idx, gap in enumerate(EXAMPLE):
            tile = root.find(f'.//*[@data-gap="{idx}"]')
            state |= 1 << p
            p += gap + 1
            self.assertIsNotNone(tile)
        p = 0
        for idx, gap in enumerate(EXAMPLE):
            tile = root.find(f'.//*[@data-gap="{idx}"]')
            self.assertEqual(int(tile.get('data-tick')), simulated_tick(with_space(state, p), 17))
            p += gap + 1
