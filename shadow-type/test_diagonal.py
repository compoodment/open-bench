from itertools import combinations
from pathlib import Path
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

from overhead import arrangements

HERE = Path(__file__).resolve().parent
NS = {'s': 'http://www.w3.org/2000/svg'}


def signatures(voxels):
    return [{tuple(dot(v) for dot in axes) for v in voxels} for axes in (
        (lambda v: v[0], lambda v: v[2]),
        (lambda v: v[1], lambda v: v[2]),
        (lambda v: v[0], lambda v: v[1]),
        (lambda v: v[0]+v[1], lambda v: v[2]),
        (lambda v: v[0]-v[1], lambda v: v[2]),
    )]


class DiagonalTests(unittest.TestCase):
    def test_every_subset_of_extras(self):
        sparse, matching, _ = arrangements()
        extra = matching - sparse
        base = signatures(sparse)
        hidden = (4, 2, 3)
        right_views = set()
        for size in range(len(extra) + 1):
            for subset in combinations(sorted(extra), size):
                views = signatures(sparse.union(subset))
                self.assertEqual(views[:3], base[:3])
                self.assertEqual(len(views[3] - base[3]), size - (hidden in subset))
                self.assertEqual(len(views[4] - base[4]), size)
                right_views.add(frozenset(views[4]))
        self.assertEqual(len(right_views), 8)
        self.assertIn((6, 3), base[3])

    def test_plate_cells(self):
        saved = (HERE / 'diagonal.svg').read_bytes()
        self.assertEqual(subprocess.check_output([sys.executable, '-B', HERE / 'diagonal.py']), saved)
        root = ET.fromstring(saved)
        sparse, matching, _ = arrangements()
        for name, start, base, extra in zip(('sum', 'difference'), (0, -4),
                                            signatures(sparse)[3:], signatures(matching-sparse)[3:],
                                            strict=True):
            panel = root.find(f".//s:g[@id='{name}']", NS)
            cells = panel.findall('s:rect', NS)
            actual = {(int(cell.get('data-u')), int(cell.get('data-z'))): cell.get('data-kind') for cell in cells}
            self.assertEqual(len(cells), 63)
            self.assertEqual(len(actual), 63)
            for u in range(start, start + 9):
                for z in range(7):
                    point = u, z
                    self.assertEqual(actual[point], {
                        (False, False): 'empty', (True, False): 'original',
                        (False, True): 'new', (True, True): 'overlap',
                    }[point in base, point in extra])