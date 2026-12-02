import subprocess
import sys
import unittest
from collections import Counter
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET

from door import EDGES, trees
from test_whole_maze import flood_all
from two_doors import census, choices


class TwoDoorsTest(unittest.TestCase):
    def test_all_pairs_against_direct_graph_update(self):
        def total(edges):
            return sum(sum(row) for row in flood_all(edges)) // 2

        histogram, fragile = Counter(), 0
        for tree in trees():
            walls = [wall for wall in EDGES if wall not in tree]
            base = total(tree)
            single = {wall: base - total((*tree, wall)) for wall in walls}
            double = {pair: base - total((*tree, *pair)) for pair in combinations(walls, 2)}
            self.assertEqual(choices(tree), (single, double), tree)
            best_first = {w for w in walls if single[w] == max(single.values())}
            best_pair = max(double.values())
            viable_first = {w for pair, saving in double.items() if saving == best_pair for w in pair}
            greedy_best = max(saving for pair, saving in double.items() if best_first.intersection(pair))
            histogram[best_pair - greedy_best] += 1
            fragile += bool(best_first & viable_first) and not best_first <= viable_first
        self.assertEqual(census()[:2], (histogram, fragile))
        self.assertEqual(histogram, {0: 2231, 2: 120, 4: 44, 6: 8, 8: 4, 10: 8})
        self.assertEqual(fragile, 180)

    def test_example_and_plate(self):
        folder = Path(__file__).parent
        sample = (folder / 'two-doors.svg').read_bytes()
        self.assertEqual(sample, subprocess.check_output([sys.executable, '-B', folder / 'two_doors.py']))
        _, _, (_, single, double) = census()
        self.assertEqual(single[5, 9], 60)
        self.assertEqual(max(v for pair, v in double.items() if (5, 9) in pair), 68)
        self.assertEqual(double[(2, 6), (6, 10)], max(double.values()))
        self.assertEqual(max(double.values()), 78)
        root = ET.fromstring(sample)
        for name, x, y, color in [('greedy-0', 186, 238, '#ffcb75'), ('greedy-1', 126, 298, '#ffcb75'),
                                  ('optimal-0', 534, 238, '#62dbc4'), ('optimal-1', 534, 298, '#62dbc4')]:
            a = root.find(f'.//*[@id="{name}"]').attrib
            self.assertEqual((a['x1'], a['x2'], a['y1'], a['y2'], a['stroke']),
                             (str(x), str(x), str(y-9), str(y+9), color))
