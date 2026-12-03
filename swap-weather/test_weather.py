import itertools
import unittest
import xml.etree.ElementTree as ET
from collections import Counter, deque
from pathlib import Path

import weather

NS = {'s': 'http://www.w3.org/2000/svg'}


def disjoint_sets(i, stop):
    if i == stop:
        yield ()
    else:
        yield from disjoint_sets(i + 1, stop)
        for rest in disjoint_sets(min(i + 2, stop), stop):
            yield (i,) + rest


def distances(parallel):
    # Walk outward from sorted, allowing swaps in either direction.
    start = tuple(range(1, 7))
    options = [s for s in disjoint_sets(0, 5) if s and (parallel or len(s) == 1)]
    queue = deque([start])
    depths = {start: 0}
    while queue:
        row = queue.popleft()
        for swaps in options:
            child = list(row)
            for i in swaps:
                child[i:i + 2] = child[i:i + 2][::-1]
            child = tuple(child)
            if child not in depths:
                depths[child] = depths[row] + 1
                queue.append(child)
    return depths


class WeatherTests(unittest.TestCase):
    def test_rounds_and_swap_counts_against_unrestricted_bfs(self):
        serial, parallel = distances(False), distances(True)
        self.assertEqual(len(parallel), 720)
        rows = list(itertools.permutations(range(1, 7)))
        self.assertEqual({row: weather.rounds(row) for row in rows}, parallel)
        self.assertEqual({row: weather.inversions(row) for row in rows}, serial)

    def test_census_matches_svg_and_independent_search(self):
        root = ET.fromstring(weather.svg())
        serial, parallel = distances(False), distances(True)
        expected = Counter((serial[row], parallel[row]) for row in serial)
        shown = {}
        for dot in root.findall('.//s:circle[@data-swaps]', NS):
            key = int(dot.attrib['data-swaps']), int(dot.attrib['data-rounds'])
            self.assertNotIn(key, shown)
            shown[key] = int(dot.find('s:title', NS).text.split()[0])
        self.assertEqual(shown, dict(expected))
        spreads = {v: max(r for s, r in shown if s == v) - min(r for s, r in shown if s == v)
                   for v in range(16)}
        self.assertEqual([v for v in spreads if spreads[v] == max(spreads.values())], [5])
        self.assertEqual(spreads[5], 3)

    def test_svg_routes_show_legal_rounds_and_five_swaps(self):
        root = ET.fromstring(weather.svg())
        for case, start, depth in [('A', (2, 4, 1, 6, 3, 5), 2),
                                   ('B', (2, 3, 4, 5, 6, 1), 5)]:
            groups = root.findall(f'.//s:g[@data-case="{case}"]', NS)
            self.assertEqual([int(g.attrib['data-round']) for g in groups], list(range(depth + 1)))
            rows = [tuple(int(t.text) for t in g.findall('s:text', NS)) for g in groups]
            self.assertEqual((rows[0], rows[-1]), (start, tuple(range(1, 7))))
            size = 0
            for a, b in zip(rows, rows[1:]):
                places = [i for i in range(6) if a[i] != b[i]]
                self.assertGreater(len(places), 0)
                self.assertEqual(len(places) % 2, 0)
                for i, j in zip(places[::2], places[1::2]):
                    self.assertEqual(i + 1, j)
                    self.assertGreater(a[i], a[j])
                    self.assertEqual((a[i], a[j]), (b[j], b[i]))
                    size += 1
            self.assertEqual(size, 5)

    def test_demo_matches_generator(self):
        self.assertEqual(Path(__file__).with_name('plate.svg').read_bytes(), weather.svg().encode())
