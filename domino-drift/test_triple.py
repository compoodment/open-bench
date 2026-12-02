import unittest
import xml.etree.ElementTree as ET
from collections import Counter

import drift
import triple


class TripleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = triple.study()

    def test_distance_and_inventory(self):
        s = self.result
        distances, ways = drift.shortest(s.adj, s.start)
        self.assertEqual(len(s.boards), 6728)
        self.assertNotIn(-1, distances)
        self.assertEqual(distances[s.end], 35)
        self.assertEqual(ways[s.end], 3939379126004565832)
        squares = [s.labels[a, b] for a, b in zip(s.witness, s.witness[1:])]
        counts = Counter(squares)
        self.assertEqual(s.inventory, tuple(counts[r*6+c] for r in range(5) for c in range(5)))
        self.assertEqual(Counter(s.inventory), {1: 16, 2: 8, 3: 1})
        self.assertEqual(counts[triple.CENTER], 3)

    def test_middle_times_from_edge_traffic(self):
        s = self.result
        # When a shortest route crosses a given edge, its prefixes and
        # suffixes can be paired freely. No hit-history state is needed.
        forward, prefixes = drift.shortest(s.adj, s.start)
        backward, suffixes = drift.shortest(s.adj, s.end)
        length = forward[s.end]
        counts = Counter()
        for (i, j), square in s.labels.items():
            if square == triple.CENTER and forward[i] + 1 + backward[j] == length:
                counts[forward[i] + 1] += prefixes[i] * suffixes[j]
        self.assertEqual(counts.pop(1), prefixes[s.end])
        self.assertEqual(counts.pop(length), prefixes[s.end])
        self.assertEqual(s.timings, {(1, k, length): v for k, v in counts.items()})
        self.assertEqual(set(counts), set(range(10, 27)))
        self.assertEqual(counts[18], max(counts.values()))
        self.assertEqual([counts[i] for i in range(10, 27)], [counts[i] for i in range(26, 9, -1)])

    def test_svg(self):
        s = self.result
        svg = ET.fromstring(triple.draw(s))
        self.assertEqual(svg.attrib['viewBox'], '0 0 900 515')
        bars = [el for el in svg if el.attrib.get('class') == 'bar']
        self.assertEqual(len(bars), 17)
        self.assertEqual({int(el.attrib['data-step']): int(el.attrib['data-routes']) for el in bars},
                         {middle: n for (_, middle, _), n in s.timings.items()})


if __name__ == '__main__':
    unittest.main()
