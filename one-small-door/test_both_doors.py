import unittest
from collections import Counter
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET

from both_doors import A, B, EXAMPLE, TRIP, census, extra_routes, render
from door import EDGES, route, trees
from whole_maze import PAIRS, distances


class BothDoorsTest(unittest.TestCase):
    def test_featured_trip(self):
        closed, a, b, both = (distances(EXAMPLE + doors) for doors in ((), (A,), (B,), (A, B)))
        i, j = TRIP
        self.assertEqual(tuple(d[i][j] for d in (closed, a, b, both)), (8, 8, 6, 4))
        path = route(EXAMPLE + (A, B), TRIP)
        self.assertEqual(path, (3, 2, 6, 10, 11))
        extra = extra_routes(a, b, both)
        self.assertEqual(len(extra), 6)
        self.assertEqual(sum(extra.values()), 12)
        self.assertEqual(sum(closed[u][v] - both[u][v] for u, v in PAIRS), 78)

    def test_census_by_fresh_graph_searches(self):
        counts = Counter()
        for tree in trees():
            singles = {e: distances(tree + (e,)) for e in EDGES if e not in tree}
            best, flags = None, []
            for a, b in combinations(singles, 2):
                both = distances(tree + (a, b))
                price = sum(both[i][j] for i, j in PAIRS)
                if best is None or price < best:
                    best, flags = price, []
                if price == best:
                    flags.append(any(both[i][j] < singles[a][i][j] and both[i][j] < singles[b][i][j]
                                     for i, j in PAIRS))
            counts['every' if all(flags) else 'some' if any(flags) else 'none'] += 1
        self.assertEqual(sum(counts.values()), 2415)
        self.assertEqual(census(), counts)

    def test_plate(self):
        saved = Path(__file__).with_name('both-doors.svg').read_bytes()
        self.assertEqual(saved, ('\n'.join(render()) + '\n').encode())
        plate = ET.fromstring(saved)
        self.assertEqual(plate.get('viewBox'), '0 0 660 500')
        dashes = [e.get('id') for e in plate.iter() if e.get('stroke-dasharray')]
        self.assertEqual(dashes, ['single-step-4', 'double-step-1', 'double-step-2'])
