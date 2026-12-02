from collections import Counter
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import drift
import encore
from test_drift import alternate_graph


class EncoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boards = drift.tilings()
        cls.adj = alternate_graph(cls.boards)
        cls.summary, cls.example = encore.study(cls.boards, cls.adj)

    def test_census(self):
        self.assertEqual(self.summary, {'pairs': 167, 'squares': 180, 'mobile': 118,
                                        'ring': 180, 'nine': 180, 'no_holes': 180})

    def test_every_featured_timing(self):
        e = self.example
        # Instead of carrying hit times along the graph, prescribe the two
        # steps up front. Count backwards, dropping edges that break the plan.
        layers, edges = drift.corridor(self.adj, e.start, e.target)
        depths = {i: k for k, layer in enumerate(layers) for i in layer}
        labeled = [(i, j, min(cell for piece in self.boards[i] ^ self.boards[j]
                             for cell in piece) == e.square) for i, j in reversed(edges)]
        actual = Counter()
        for first in range(1, len(layers)):
            for second in range(first+1, len(layers)):
                ways = Counter({e.target: 1})
                for i, j, match in labeled:
                    if match == (depths[j] in (first, second)):
                        ways[i] += ways[j]
                if ways[e.start]:
                    actual[first, second] = ways[e.start]
        self.assertEqual(e.timing, actual)
        self.assertEqual((len(actual), sum(actual.values())), (29, 12199024))
        self.assertEqual(e.square, 7)

    def test_small_case_by_walking_each_route(self):
        # 264 paths are small enough to check without any counting DP.
        a, b = 31, 70
        layers, edges = drift.corridor(self.adj, b, a)
        following = {i: [] for layer in layers for i in layer}
        for i, j in edges:
            following[i].append((j, min(cell for p in self.boards[i] ^ self.boards[j] for cell in p)))

        def walk(i, rev):
            if i == a:
                yield rev[::-1]
            for j, s in following[i]:
                yield from walk(j, rev + (s,))

        paths = list(walk(b, ()))
        self.assertEqual(len(paths), 264)
        records = [r for r in encore.repeated_squares(self.boards, self.adj)
                   if (r.start, r.target) == (a, b)]
        self.assertEqual(len(records), 1)
        r = records[0]
        self.assertEqual({s for s, n in Counter(paths[0]).items() if n == 2}, {r.square})
        actual, between = Counter(), set(range(drift.N))
        for path in paths:
            x, y = [i for i, s in enumerate(path) if s == r.square]
            actual[x+1, y+1] += 1
            between &= set(path[x+1:y])
        self.assertEqual(r.timing, actual)
        self.assertEqual(r.intervening, sum(1 << s for s in between))
        self.assertEqual(len(between), 8)

    def test_saved_picture(self):
        svg = encore.draw(self.boards, self.summary, self.example)
        self.assertEqual(svg, Path(__file__).with_name('encore-square.svg').read_text(encoding='utf-8'))
        root = ET.fromstring(svg)
        cells = {(int(g.get('data-first')), int(g.get('data-second'))): int(g.get('data-routes'))
                 for g in root.findall('.//{*}g[@class="timing"]')}
        self.assertEqual(len(cells), 35)
        self.assertEqual({k: n for k, n in cells.items() if n}, self.example.timing)
        ring = {int(g.get('data-square')) for g in root.findall('.//{*}g[@class="ring"]')}
        self.assertEqual(ring, encore.ring(self.example.square) | {self.example.square})


if __name__ == '__main__':
    unittest.main()
