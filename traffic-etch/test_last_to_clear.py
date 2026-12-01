import itertools
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from last_to_clear import N, GOLD, render


def first_clear(mask, n):
    """Independent simultaneous road update; no marker matching."""
    width = (1 << n) - 1
    seen = set()
    while mask not in seen:
        left = (mask >> 1) | ((mask & 1) << (n - 1))
        moving = mask & ~left
        if moving == mask:
            return len(seen)
        seen.add(mask)
        mask = (mask ^ moving) | (((moving << 1) | (moving >> (n - 1))) & width)
    return None


class CensusTest(unittest.TestCase):
    def test_plate_matches_every_start(self):
        rows = [Counter() for _ in range(N + 1)]
        for mask in range(1 << N):
            rows[mask.bit_count()][first_clear(mask, N)] += 1
        for k in range(N // 2 + 1, N + 1):
            self.assertEqual(list(rows[k]), [None])
        saved = Path(__file__).with_name('last-to-clear.svg').read_text()
        self.assertEqual(saved, render())
        cells = [g for g in ET.fromstring(saved).iter() if 'data-cars' in g.attrib]
        expected = set(itertools.product(range(N // 2 + 1), range(N // 2)))
        self.assertEqual(len(cells), len(expected))
        for g in cells:
            k, t, count = (int(g.attrib['data-' + key]) for key in ('cars', 'tick', 'count'))
            expected.remove((k, t))
            self.assertEqual(count, rows[k][t])
            self.assertEqual(g[1].attrib['stroke'] == GOLD, t == max(rows[k]))
        for k, row in enumerate(rows[:N // 2 + 1]):
            self.assertEqual(max(row), max(k - 1, 0))

    def test_packed_examples_of_both_parities(self):
        for n in range(2, 65):
            for k in range(n // 2 + 1):
                self.assertEqual(first_clear((1 << k) - 1, n), max(k - 1, 0))
