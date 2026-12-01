from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from disjoint_twins import render, twins


class DisjointTwinsTest(unittest.TestCase):
    def test_layers_and_shadows(self):
        a, b, extras = twins()
        self.assertEqual((len(a), len(b), len(a & b)), (10, 10, 0))
        self.assertEqual({(x, y, 1-z) for x, y, z in a}, b)
        self.assertEqual(len(extras), 4)
        self.assertLessEqual(extras, a | b)
        views = (lambda x,y,z: (x,z), lambda x,y,z: (y,z), lambda x,y,z: (x,y),
                 lambda x,y,z: (x+y,z), lambda x,y,z: (x-y,z))
        differences = []
        for view in views:
            ca, cb = (Counter(view(*p) for p in solid) for solid in (a, b))
            self.assertEqual(set(ca), set(cb))
            differences.append(sum(ca[p] != cb[p] for p in ca))
            self.assertEqual(*(Counter(view(*p) for p in solid - extras) for solid in (a, b)))
        self.assertEqual(differences, [4, 4, 0, 4, 0])

    def test_exhaustive_layer_bound(self):
        # Disjoint twins must use the same occupied floors (the side views
        # include height). They need at least two floors to match from above.
        grid = list(product(range(5), repeat=2))
        seen = defaultdict(list)
        matches = Counter()
        for n in range(1, 6):
            for shape in combinations(grid, n):
                rays = tuple(tuple(sorted(v)) for v in zip(*((x, y, x+y, x-y) for x,y in shape)))
                key = tuple(frozenset(v) for v in rays)
                points = frozenset(shape)
                for other, counts in seen[key]:
                    if points.isdisjoint(other):
                        matches[len(other), n, counts == rays] += 1
                seen[key].append((points, rays))
        self.assertEqual(matches, {(4, 4, True): 5, (5, 5, False): 20})
        # Also rule out <4 against a *larger* opposite floor: every point
        # of its partner must lie in the same four sets of lit rays.
        for n in range(1, 4):
            for shape in combinations(grid, n):
                keys = tuple(set(v) for v in zip(*((x, y, x+y, x-y) for x,y in shape)))
                allowed = [(x,y) for x,y in grid if (x,y) not in shape
                           and all(v in k for v,k in zip((x,y,x+y,x-y), keys))]
                coverage = tuple(set(v) for v in zip(*((x,y,x+y,x-y) for x,y in allowed)))
                self.assertNotEqual(keys, coverage)
        # With <=9 each there can now only be two floors of <=5 cubes.
        # At two floors the common footprint forces an exact swap: a cube
        # missing at its original height has exactly one other place to go.
        # A count-changing 5+5 floor therefore costs 10 in each sculpture.

    def test_saved_plate(self):
        svg = '\n'.join(render()) + '\n'
        self.assertEqual(Path(__file__).with_name('disjoint-twins.svg').read_text(encoding='utf-8'), svg)
        root = ET.fromstring(svg)
        ns = '{http://www.w3.org/2000/svg}'
        groups = {g.get('id'): g for g in root.iter(ns+'g') if g.get('id')}
        self.assertEqual([len(g.findall(ns+'rect')) for g in groups.values()], [16]*4 + [8, 8, 16, 14, 14])
        self.assertEqual([len(g.findall(ns+'circle')) for g in groups.values()], [1]*4 + [4, 4, 0, 4, 0])
