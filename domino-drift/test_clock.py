from collections import Counter
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import clock
import drift
from test_drift import alternate_graph


class FlipClockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boards = drift.tilings()
        cls.result = clock.study(cls.boards, drift.graph(cls.boards))

    def test_explicit_shortest_routes(self):
        boards = self.boards
        adj = alternate_graph(boards)
        labels = {(i, j): min(a for a, _ in boards[i] - boards[j])
                  for i, neighbors in enumerate(adj) for j in neighbors}
        histogram, twenty = Counter(), Counter()
        examples = self.result[2]
        for b in range(len(adj)):
            layers, seen = [{b}], {b}
            for _ in range(6):
                following = set().union(*(adj[i] for i in layers[-1])) - seen
                layers.append(following)
                seen |= following
            back = {i: [(j, labels[i, j]) for j in adj[i] & layers[d-1]]
                    for d in range(1, 7) for i in layers[d]}

            def paths(i, prefix=()):
                if i == b:
                    yield prefix
                else:
                    for j, square in back[i]:
                        yield from paths(j, prefix + (square,))

            for a in layers[6]:
                if a >= b:
                    continue
                count, rows = 0, {}
                for path in paths(a):
                    self.assertEqual(len(set(path)), 6)
                    for step, square in enumerate(path):
                        rows.setdefault(square, [0] * 6)[step] += 1
                    count += 1
                self.assertEqual(len(rows), 6)  # The same squares occur on every shortest path.
                fixed = sum(count in row for row in rows.values())
                histogram[fixed] += 1
                if count == 20:
                    twenty[fixed] += 1
                    if (a, b) == examples[fixed][:2]:
                        self.assertEqual(dict(examples[fixed][2]), rows)
        self.assertEqual(histogram, self.result[0])
        self.assertEqual(histogram, {0: 6228, 1: 140, 2: 58})
        self.assertEqual(twenty, self.result[1])
        self.assertEqual(twenty, {0: 52, 1: 100})

    def test_saved_picture(self):
        svg = clock.draw(self.boards, *self.result)
        self.assertEqual(svg, Path(__file__).with_name('flip-clock.svg').read_text(encoding='utf-8'))
        tiles = ET.fromstring(svg).findall('{*}g')
        expected = [(square, step, n) for fixed in (1, 0) for square, row in self.result[2][fixed][2]
                    for step, n in enumerate(row, 1)]
        self.assertEqual([(int(t.get('data-square')), int(t.get('data-step')), int(t.get('data-n')))
                          for t in tiles], expected)
        self.assertEqual([step for _, step, n in expected if n == 20], [6])


if __name__ == '__main__':
    unittest.main()
