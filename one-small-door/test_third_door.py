import unittest
from collections import Counter
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET

from door import EDGES, route, trees
from third_door import survey, render
from whole_maze import PAIRS, distances


class ThirdDoorTest(unittest.TestCase):
    def test_featured_trip(self):
        _, _, (tree, doors, (i, j)) = survey()
        for size in range(3):
            for subset in combinations(doors, size):
                self.assertEqual(distances(tree + subset)[i][j], 7)
        path = route(tree + doors, (i, j))
        self.assertEqual(len(path) - 1, 3)
        self.assertEqual({tuple(sorted(e)) for e in zip(path, path[1:])}, set(doors))

    def test_fresh_graph_searches(self):
        histogram, optimal_count = Counter(), 0
        for tree in trees():
            closed = [e for e in EDGES if e not in tree]
            pairs = {p: distances(tree + p) for p in combinations(closed, 2)}
            best_cost, best_gain, peak = float('inf'), 0, 0
            for opened in combinations(closed, 3):
                full = distances(tree + opened)
                reductions = [min(pairs[p][i][j] for p in combinations(opened, 2)) - full[i][j]
                              for i, j in PAIRS]
                cost = sum(full[i][j] for i, j in PAIRS)
                gain = max(reductions)
                if cost < best_cost:
                    best_cost, best_gain = cost, gain
                elif cost == best_cost:
                    best_gain = max(best_gain, gain)
                peak = max(peak, gain)
            histogram[peak] += 1
            optimal_count += best_gain > 0
        self.assertEqual(sum(histogram.values()), 2415)
        self.assertEqual(survey()[:2], (histogram, optimal_count))

    def test_plate(self):
        saved = Path(__file__).with_name('third-door.svg').read_bytes()
        self.assertEqual(saved, ('\n'.join(render()) + '\n').encode())
        plate = ET.fromstring(saved)
        self.assertEqual(plate.get('viewBox'), '0 0 660 714')
        dashed = [e.get('id') for e in plate.iter() if e.get('stroke-dasharray')]
        self.assertEqual(dashed, ['p3-step-0', 'p3-step-1', 'p3-step-2'])
        self.assertEqual(sum('-door-' in e.get('id', '') for e in plate.iter()), 9)
