import itertools
import unittest
from collections import Counter
from math import comb
from xml.etree import ElementTree as ET

from valley_histogram import SERIES, clearing_counts, render


class ValleyHistogramTests(unittest.TestCase):
    def test_against_simulation(self):
        for k in range(1, 10):
            with self.subTest(k=k):
                n = 2*k
                mask = (1 << n) - 1
                brute = Counter()
                for cars in itertools.combinations(range(n), k):
                    road = sum(1 << i for i in cars)
                    for tick in range(k):
                        blocked = road & ((road >> 1) | ((road & 1) << (n-1)))
                        if not blocked:
                            brute[tick] += 1
                            break
                        moving = road ^ blocked
                        road = blocked | ((moving << 1) & mask) | (moving >> (n-1))
                    else:
                        self.fail(f'did not clear: {cars}')
                self.assertEqual(clearing_counts(k), tuple(brute[t] for t in range(k)))

    def test_closed_forms(self):
        for k in (1, 2, 3, 5, *(row[0] for row in SERIES)):
            with self.subTest(k=k):
                counts = clearing_counts(k)
                self.assertEqual(sum(counts), comb(2*k, k))
                self.assertEqual(counts[0], 2)
                self.assertEqual(counts[-1], 2 * comb(2*k-2, k-1))
                if k >= 3:
                    self.assertEqual(counts[-2], 2*k * (comb(2*k-4, k-2) // (k-1)))
        with self.assertRaises(ValueError):
            clearing_counts(0)

    def test_svg_bars(self):
        ns = '{http://www.w3.org/2000/svg}'
        bars = [el for el in ET.fromstring(render()).iter(ns + 'rect') if el.get('class') == 'bar']
        seen = set()
        for k, color in SERIES:
            counts = clearing_counts(k)[::-1]
            for i, count in enumerate([*counts[:8], sum(counts[8:])]):
                if not count:
                    continue
                matches = [el for el in bars if (int(el.get('data-slots')), int(el.get('data-early'))) == (2*k, i)]
                self.assertEqual(len(matches), 1)
                el = matches[0]
                seen.add(el)
                self.assertEqual(int(el.get('data-count')), count)
                self.assertEqual(el.get('fill'), color)
                self.assertAlmostEqual(float(el.get('height')), 360*count/comb(2*k, k), places=3)
                self.assertIn(f'{count:,}', el.find(ns + 'title').text)
        self.assertEqual(seen, set(bars))
