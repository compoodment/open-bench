from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from deadline_ties import SIZES, joint_counts, render, spare_counts
from valley_histogram import clearing_counts


class DeadlineTiesTests(unittest.TestCase):
    def test_exact_joint_counts_by_enumeration(self):
        for k in range(1, 9):
            observed = Counter()
            for cars in combinations(range(2*k), k):
                heights = [position - 2*i for i, position in enumerate(cars)]
                low = min(heights)
                minima = [i for i, height in enumerate(heights) if height == low]
                lengths = [b-a for a, b in zip(minima, minima[1:] + [minima[0]+k])]
                longest = max(lengths)
                observed[longest-1, lengths.count(longest) if longest > 1 else 0] += 1
            self.assertEqual(joint_counts(k), observed, k)

    def test_large_ring_marginals(self):
        for n in SIZES:
            k = n//2
            summed = Counter()
            for (tick, _), v in joint_counts(k).items():
                summed[tick] += v
            self.assertEqual(sum(summed.values()), comb(n, k))
            self.assertEqual(tuple(summed[tick] for tick in range(k)), clearing_counts(k))
            # At the highest possible positive spare count, all stretches
            # have two cars and the gaps alternate 2, 0. Four phase choices.
            spares = spare_counts(k)
            self.assertEqual((max(spares), spares[k//2]), (k//2, 4))

    def test_saved_chart(self):
        saved = Path(__file__).with_name('deadline-ties.svg').read_text(encoding='utf-8')
        self.assertEqual(saved, render())
        points = {}
        for node in ET.fromstring(saved).findall('.//*[@data-count]'):
            key = int(node.get('data-slots')), int(node.get('data-minimum'))
            self.assertNotIn(key, points)
            self.assertTrue(156 < float(node.get('cy')) < 444)
            points[key] = int(node.get('data-count'))
        self.assertEqual(set(points), {(n, s) for n in SIZES for s in (2, 3, 4)})
        self.assertEqual([points[16, s] for s in (2, 3, 4)], [436, 36, 4])
        for s in (2, 3, 4):
            shares = [points[n, s] / comb(n, n//2) for n in SIZES]
            self.assertTrue(all(b < a for a, b in zip(shares, shares[1:])))
