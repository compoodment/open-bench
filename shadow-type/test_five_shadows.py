import unittest
from itertools import combinations, product
from pathlib import Path
from xml.etree import ElementTree as ET

from five_shadows import audit, render
from overhead import arrangements


def shadow(voxels, views):
    xz = {(x, z) for x, y, z in voxels}
    yz = {(y, z) for x, y, z in voxels}
    xy = {(x, y) for x, y, z in voxels}
    plus = {(x + y, z) for x, y, z in voxels}
    minus = {(x - y, z) for x, y, z in voxels}
    return tuple((xz, yz, xy, plus, minus)[i] for i in views)


class FiveShadowsTest(unittest.TestCase):
    def test_full_grid_add_and_remove_checks(self):
        base, _, _ = arrangements()
        grid = set(product(range(5), range(5), range(7)))
        unique = []
        for n in range(1, 6):
            for views in combinations(range(5), n):
                with self.subTest(views=views):
                    goal = shadow(base, views)
                    # Any extra must survive an insertion, even if the alternate
                    # sculpture also leaves some original cubes out.
                    allowed = {v for v in grid if shadow(base | {v}, views) == goal}
                    self.assertEqual(shadow(allowed, views), goal)
                    forced = {v for v in allowed if shadow(allowed - {v}, views) != goal}
                    self.assertEqual(audit(base, views), (allowed, forced))
                    if allowed == forced:
                        unique.append(views)
        self.assertEqual([v for v in unique if len(v) < 3], [(0, 4)])
        self.assertIn((0, 1, 2, 3, 4), unique)
        self.assertEqual(audit(base, (0, 1, 2, 3))[0] - base, {(4, 2, 3)})

    def test_saved_matrix(self):
        plate = Path(__file__).with_name('five-shadows.svg').read_text()
        self.assertEqual(plate, '\n'.join(render()) + '\n')
        base, _, _ = arrangements()
        rows = [g for g in ET.fromstring(plate).iter() if 'data-pair' in g.attrib]
        self.assertEqual(len(rows), 10)
        self.assertEqual({g.get('data-pair') for g in rows},
                         {f'{i},{j}' for i, j in combinations(range(5), 2)})
        for g in rows:
            pair = tuple(map(int, g.get('data-pair').split(',')))
            allowed, forced = audit(base, pair)
            self.assertEqual(int(g.get('data-allowed')), len(allowed))
            self.assertEqual(int(g.get('data-forced')), len(forced))
            self.assertEqual(list(g)[1].get('fill'), '#a0e1cd' if pair == (0, 4) else '#23373e')
