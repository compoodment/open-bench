import itertools
from pathlib import Path
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

from shadow_type import A, H, build
from overhead import arrangements

HERE = Path(__file__).resolve().parent
NS = {'s': 'http://www.w3.org/2000/svg'}


class ShadowTypeTests(unittest.TestCase):
    def test_third_shadow(self):
        sparse, matching, solid = arrangements()
        self.assertTrue(sparse < matching < solid)
        self.assertEqual(tuple(map(len, (sparse, matching, solid))), (18, 21, 51))
        top = {(x, y) for x, y, z in sparse}
        self.assertEqual(len(top), 8)
        self.assertEqual({(x, y) for x, y, z in matching}, top)
        for voxels in (sparse, matching, solid):
            for axis, glyph in enumerate((H, A)):
                self.assertEqual({(v[axis], v[2]) for v in voxels},
                                 {(i, z) for z, row in enumerate(reversed(glyph))
                                  for i, pixel in enumerate(row) if pixel == '#'})
        # Exhaust the grid: every omitted position must violate a shadow.
        for x, y, z in itertools.product(range(5), range(5), range(7)):
            self.assertEqual((x, y, z) in matching,
                             (x, y) in top and H[6-z][x] == A[6-z][y] == '#')
        self.assertEqual(sum(max(h.count('#'), a.count('#')) for h, a in zip(H, A)), len(sparse))

    def test_overhead_plate(self):
        saved = (HERE / 'overhead.svg').read_bytes()
        self.assertEqual(subprocess.check_output([sys.executable, '-B', HERE / 'overhead.py']), saved)
        root = ET.fromstring(saved)
        for name, voxels in zip(('sparse', 'matching', 'solid'), arrangements()):
            group = root.find(f".//s:g[@id='{name}']", NS)
            self.assertEqual(int(group.get('data-cubes')), len(voxels))
            rects = group.findall("s:g[@class='footprint']/s:rect", NS)
            top = {(x, y) for x, y, z in voxels}
            self.assertEqual([r.get('fill') != '#23373e' for r in rects],
                             [(x, y) in top for y in range(5) for x in range(5)])

    def test_all_small_layer_extrema(self):
        points = tuple(itertools.product(range(3), repeat=2))
        possible_counts = {}
        for bits in itertools.product((False, True), repeat=9):
            selected = [point for point, on in zip(points, bits) if on]
            key = tuple(''.join('#' if any(p[axis] == i for p in selected) else '.'
                                for i in range(3)) for axis in (0, 1))
            possible_counts.setdefault(key, []).append(len(selected))
        patterns = [''.join(p) for p in itertools.product('.#', repeat=3)]
        for x, y in itertools.product(patterns, repeat=2):
            counts = possible_counts.get((x, y))
            for fill in (False, True):
                with self.subTest(x=x, y=y, fill=fill):
                    if counts is None:
                        with self.assertRaises(ValueError):
                            build((x,), (y,), fill=fill)
                    else:
                        self.assertEqual(len(build((x,), (y,), fill=fill)),
                                         max(counts) if fill else min(counts))

    def test_plate(self):
        saved = (HERE / 'sample.svg').read_bytes()
        self.assertEqual(subprocess.check_output([sys.executable, '-B', HERE / 'shadow_type.py']), saved)
        root = ET.fromstring(saved)
        for glyph, rows in [('H', H), ('A', A)]:
            rects = root.findall(f".//s:g[@id='shadow-{glyph}']/s:rect", NS)
            self.assertEqual([r.get('fill') != '#23373e' for r in rects],
                             [pixel == '#' for row in rows for pixel in row])
        for fill, name in [(False, 'sparse'), (True, 'solid')]:
            cubes = build(H, A, fill=fill)
            for axis, rows in enumerate((H, A)):
                shadow = tuple(''.join('#' if any(v[axis] == x and v[2] == z for v in cubes) else '.'
                                       for x in range(5)) for z in reversed(range(7)))
                self.assertEqual(shadow, rows)
            group = root.find(f".//s:g[@id='{name}']", NS)
            self.assertEqual(int(group.get('data-cubes')), len(cubes))
            face_count = sum(tuple(v[j] + (i == j) for j in range(3)) not in cubes
                             for v in cubes for i in range(3))
            self.assertEqual(len(group.findall('s:polygon', NS)), face_count)
