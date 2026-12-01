from collections import Counter
from itertools import combinations, product
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from shadow_twins import render, twins


def planar_rays(x, y):
    return x, y, x+y, x-y


class ShadowTwinTest(unittest.TestCase):
    def test_match_even_with_counts(self):
        a, b = twins()
        self.assertEqual((len(a), len(b), len(a & b)), (8, 8, 0))
        self.assertLessEqual(a | b, set(product(range(4), range(4), range(2))))
        for i in range(4):
            self.assertEqual(Counter((planar_rays(x, y)[i], z) for x, y, z in a),
                             Counter((planar_rays(x, y)[i], z) for x, y, z in b))
        self.assertEqual(Counter((x, y) for x, y, _ in a), Counter((x, y) for x, y, _ in b))
        # The sixth view distinguishes them without needing counts at all.
        self.assertNotEqual({(x+2*y, z) for x, y, z in a}, {(x+2*y, z) for x, y, z in b})

    def test_no_smaller_count_twins_in_original_grid(self):
        # After removing shared cubes, any changed layer must have at least
        # four cubes per twin. The overhead counts require two changed layers.
        plane = tuple(product(range(5), repeat=2))
        for n in range(1, 4):
            signatures = set()
            for shape in combinations(plane, n):
                signature = tuple(tuple(sorted(ray)) for ray in zip(*(planar_rays(*p) for p in shape)))
                self.assertNotIn(signature, signatures)
                signatures.add(signature)

    def test_plate(self):
        svg = '\n'.join(render()) + '\n'
        self.assertEqual(svg, Path(__file__).with_name('shadow-twins.svg').read_text(encoding='utf-8'))
        root = ET.fromstring(svg)
        ns = {'s': 'http://www.w3.org/2000/svg'}
        a, b = twins()
        for i in range(5):
            expected = Counter(((planar_rays(x, y)[i], z) if i < 2 else (x, y) if i == 2
                                else (planar_rays(x, y)[i-1], z)) for x, y, z in a)
            cells = root.findall(f'.//s:g[@id="view-{i}"]/s:rect', ns)
            painted = {(int(c.get('data-u')), int(c.get('data-v'))): int(c.get('data-count')) for c in cells}
            self.assertEqual({p: n for p, n in painted.items() if n}, expected)
        for name, solid in (('A', a), ('B', b)):
            for z in range(2):
                cells = root.findall(f'.//s:g[@id="{name}-floor-{z}"]/s:rect', ns)
                self.assertEqual(len(cells), 16)
                self.assertEqual({(int(c.get('data-u')), int(c.get('data-v')), z)
                                  for c in cells if c.get('data-count') == '1'},
                                 {p for p in solid if p[2] == z})
            panel = root.find(f'.//s:g[@id="slant-{name}"]', ns)
            counts = Counter((x+2*y, z) for x, y, z in solid)
            other = Counter((x+2*y, z) for x, y, z in (b if name == 'A' else a))
            cells = panel.findall('s:rect', ns)
            self.assertEqual(len(cells), 20)
            rings = {(float(c.get('cx')), float(c.get('cy'))) for c in panel.findall('s:circle', ns)}
            for c in cells:
                p = int(c.get('data-u')), int(c.get('data-v'))
                self.assertEqual(int(c.get('data-count')), counts[p])
                self.assertEqual((float(c.get('x'))+9.5, float(c.get('y'))+9.5) in rings, counts[p] != other[p])
