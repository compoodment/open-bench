import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from fractions import Fraction
from pathlib import Path

from door import CELLS, EDGES, MIDDLE, RIM, census, render


def tree_count(vertices, edges):
    """Count trees by a Laplacian cofactor; parallel edges count separately."""
    index = {v: i for i, v in enumerate(vertices)}
    n = len(index)
    laplacian = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for a, b in edges:
        i, j = index[a], index[b]
        if i != j:
            laplacian[i][i] += 1
            laplacian[j][j] += 1
            laplacian[i][j] -= 1
            laplacian[j][i] -= 1
    determinant = 1
    for k in range(n - 1):
        pivot = laplacian[k][k]
        if not pivot:
            return 0
        determinant *= pivot
        for i in range(k + 1, n - 1):
            multiplier = laplacian[i][k] / pivot
            for j in range(k + 1, n - 1):
                laplacian[i][j] -= multiplier * laplacian[k][j]
    assert determinant == int(determinant)
    return int(determinant)


def independent_counts(door):
    """Weight each simple detour by the trees that contain it."""
    edges = [edge for edge in EDGES if edge != door]
    start, end = door
    stack, histogram = [(start,)], Counter()
    while stack:
        path = stack.pop()
        if path[-1] == end:
            # Contract the path to one vertex. Do not merge parallel edges.
            mapping = {v: start if v in path else v for v in CELLS}
            vertices = sorted(set(mapping.values()))
            contracted = [(mapping[a], mapping[b]) for a, b in edges]
            histogram[len(path) - 1] += tree_count(vertices, contracted)
            continue
        for a, b in edges:
            if b == path[-1]:
                a, b = b, a
            if a == path[-1] and b not in path:
                stack.append(path + (b,))
    return histogram


class DoorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.total, cls.counts, cls.tree, cls.path = census()

    def test_exact_census_via_contraction(self):
        self.assertEqual(self.total, tree_count(CELLS, EDGES))
        for door in (RIM, MIDDLE):
            self.assertEqual(self.counts[door], independent_counts(door))
            self.assertEqual(sum(self.counts[door].values()),
                             tree_count(CELLS, [e for e in EDGES if e != door]))

    def test_example_traverses_every_cell(self):
        self.assertEqual((self.path[0], self.path[-1]), MIDDLE)
        self.assertCountEqual(self.path, CELLS)
        self.assertEqual({tuple(sorted(pair)) for pair in zip(self.path, self.path[1:])},
                         set(self.tree))
        self.assertNotIn(MIDDLE, self.tree)

    def test_plate_matches_the_census(self):
        svg = '\n'.join(render()) + '\n'
        self.assertEqual(svg, Path(__file__).with_name('plate.svg').read_text(encoding='utf-8'))
        root = ET.fromstring(svg)
        by_id = {node.attrib['id']: node for node in root.iter() if 'id' in node.attrib}
        self.assertEqual(by_id['detour'].attrib['points'].split(), [
            f'{98 + v % 4 * 56},{204 + v // 4 * 56}' for v in self.path])
        mark = by_id['shortcut'].attrib
        self.assertEqual(tuple(mark[k] for k in ('x1', 'y1', 'x2', 'y2')),
                         ('510', '260', '566', '260'))
        for door, name in ((RIM, 'rim'), (MIDDLE, 'middle')):
            total = sum(self.counts[door].values())
            for steps, count in self.counts[door].items():
                bar = by_id[f'{name}-{steps}']
                self.assertAlmostEqual(float(bar.attrib['height']), 145 * count / total, places=3)
                self.assertIn(f'{count} of {total}', bar[0].text)


if __name__ == '__main__':
    unittest.main()
