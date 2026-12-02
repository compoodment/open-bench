from collections import Counter
from itertools import permutations
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import drift
import precedence
from test_drift import alternate_graph


class FlipQueueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boards = drift.tilings()
        cls.adj = alternate_graph(cls.boards)
        cls.counts, cls.repeats, cls.six, cls.example = precedence.study(cls.boards, cls.adj)

    def test_all_pairs(self):
        census, _ = drift.census(self.adj)
        self.assertEqual(self.counts, {d: sum(c.values()) for d, c in census.items()})
        self.assertEqual(sum(self.counts.values()), 39340)
        self.assertEqual(sum(self.repeats.values()), 167)
        self.assertEqual(min(self.repeats), 10)
        self.assertEqual(sum(n for (fixed, rules), n in self.six.items() if not fixed and rules), 6196)
        self.assertEqual(self.six[0, 0], 32)

    def routes(self, a, b):
        # Walk in the opposite direction and recover each flip from occupied cells.
        _, edges = drift.corridor(self.adj, b, a)
        prefixes = {b: [()]}
        for i, j in edges:
            square = min(cell for piece in self.boards[i] ^ self.boards[j] for cell in piece)
            prefixes.setdefault(j, []).extend(path + (square,) for path in prefixes[i])
        return {p[::-1] for p in prefixes[a]}

    def test_every_featured_order(self):
        n, a, b, count, before, ranks = self.example
        squares = sorted(bit.bit_length() - 1 for bit in before)
        named = dict(zip(squares, 'ABCDEF'))
        rules = ['AB', 'BC', 'ED', 'EF', 'FB']
        self.assertEqual({named[i.bit_length()-1] + named[j.bit_length()-1]
                          for i, j in precedence.covers(before)}, set(rules))
        actual = {tuple(named[s] for s in route) for route in self.routes(a, b)}
        expected = {p for p in permutations('ABCDEF')
                    if all(p.index(x) < p.index(y) for x, y in rules)}
        self.assertEqual(actual, expected)
        self.assertEqual(len(actual), count)
        self.assertEqual((n, count), (9, 14))
        for s in squares:
            steps = {p.index(named[s]) + 1 for p in actual}
            self.assertEqual(steps, ranks[1 << s])
            self.assertGreater(len(steps), 1)

    def test_a_repeated_square(self):
        routes = self.routes(31, 70)
        self.assertEqual(len(routes), 264)
        inventories = {tuple(sorted(Counter(p).items())) for p in routes}
        self.assertEqual(len(inventories), 1)
        self.assertEqual(max(n for _, n in inventories.pop()), 2)

    def test_saved_picture(self):
        svg = precedence.draw(self.boards, self.counts, self.repeats, self.six, self.example)
        self.assertEqual(svg, Path(__file__).with_name('flip-queue.svg').read_text(encoding='utf-8'))
        root = ET.fromstring(svg)
        self.assertEqual(len(root.findall('.//{*}path[@marker-end]')), 5)
        self.assertEqual(len(root.findall('.//{*}circle[@r="7"]')), 36)


if __name__ == '__main__':
    unittest.main()
