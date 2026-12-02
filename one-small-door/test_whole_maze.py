import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from door import CELLS, EDGES, trees
from whole_maze import census, scores


def flood_all(edges):
    """Independent shortest paths: expand bitset frontiers one hop at a time."""
    adjacent = [0] * len(CELLS)
    for a, b in edges:
        adjacent[a] |= 1 << b
        adjacent[b] |= 1 << a
    rows = []
    full = (1 << len(CELLS)) - 1
    for a in CELLS:
        reached = frontier = 1 << a
        row = [0] * len(CELLS)
        step = 0
        while reached != full:
            step += 1
            new = 0
            while frontier:
                bit = frontier & -frontier
                new |= adjacent[bit.bit_length() - 1]
                frontier ^= bit
            frontier = new & ~reached
            if not frontier:
                raise ValueError('disconnected maze')
            reached |= frontier
            for b in CELLS:
                if frontier & (1 << b):
                    row[b] = step
        rows.append(row)
    return rows


class WholeMazeTest(unittest.TestCase):
    def test_all_doors_against_direct_graph_update(self):
        histogram = Counter()
        for tree in trees():
            before = flood_all(tree)
            actual = scores(tree)
            expected = {}
            for a, b in set(EDGES) - set(tree):
                after = flood_all((*tree, (a, b)))
                savings = [before[i][j] - after[i][j] for j in CELLS for i in range(j)]
                expected[a, b] = before[a][b], sum(savings), sum(map(bool, savings))
            self.assertEqual(actual, expected, tree)
            longest = max(d for d, _, _ in expected.values())
            histogram[max(s for _, s, _ in expected.values()) -
                      max(s for d, s, _ in expected.values() if d == longest)] += 1
        self.assertEqual(histogram, census()[0])
        self.assertEqual((sum(histogram.values()), histogram[0], max(histogram), histogram[30]),
                         (2415, 1185, 30, 2))

    def test_plate_matches_cli_and_example(self):
        folder = Path(__file__).parent
        sample = (folder / 'neighborhood.svg').read_bytes()
        self.assertEqual(sample, subprocess.check_output([sys.executable, '-B', folder / 'whole_maze.py']))
        root = ET.fromstring(sample)
        _, (_, options) = census()
        for i, (_, saved, helped) in enumerate(options.values()):
            name = chr(65 + i)
            bar = root.find(f'.//*[@id="saving-{name}"]')
            marker = root.find(f'.//*[@id="wall-{name}"]')
            self.assertEqual(bar.attrib['fill'], marker.attrib['fill'])
            self.assertEqual(bar[0].text, f'{name}: {saved} steps saved across {helped} pairs')
        self.assertEqual(options[9, 10], (5, 20, 9))
        self.assertEqual(options[5, 6], (3, 50, 25))
