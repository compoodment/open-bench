import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from itertools import combinations
from pathlib import Path

from pinhole import GRID, RIM, sealed
from pocket_floor import example, partners, plate
from switch_catalog import pockets, switches
from test_shadows import components, line_counts


class PocketFloorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.counts, cls.pairs = partners()

    def test_pocket_growth_against_every_rim_extension(self):
        counts = Counter()
        for p in GRID - RIM:
            x, y = p
            rim = {q for q in GRID if max(abs(x - q[0]), abs(y - q[1])) == 1}
            pool = GRID - rim - {p}
            for k in range(5):
                for extra in combinations(pool, k):
                    shape = rim.union(extra)
                    if components(shape) == [8+k] and sealed(shape) == {p}:
                        counts[8+k] += 1
        self.assertEqual(self.counts, counts)
        self.assertEqual(counts, {8: 16, 9: 144, 10: 780, 11: 3380, 12: 12728})

    def test_partners_match_when_filled_by_columns_instead(self):
        self.assertEqual(partners(transpose=True), (self.counts, self.pairs))

    def test_no_new_pairs_beyond_the_known_four_pixel_switch(self):
        expected = set()
        for a, b in switches():
            for shared in pockets(a, b):
                p, q = a | shared, b | shared
                expected.add((p, q) if sealed(p) else (q, p))
        self.assertEqual(self.pairs, expected)
        self.assertEqual(len(expected), 48)
        for p, q in self.pairs:
            self.assertEqual(components(p), [12])
            self.assertEqual(components(q), [12])
            self.assertEqual(len(sealed(p)), 1)
            self.assertFalse(sealed(q))
            for d in ((1, 0), (0, 1), (1, 1), (1, -1)):
                self.assertEqual(line_counts(p, d), line_counts(q, d))

    def test_plate_matches_sample_and_pair(self):
        sample = Path(__file__).with_name('pocket-floor.svg').read_text(encoding='utf-8')
        self.assertEqual(plate(self.counts, self.pairs), sample)
        root = ET.fromstring(sample)
        a, b = example(self.pairs)
        for i, shape in enumerate((a, b)):
            panel = next(el for el in root.iter() if el.get('id') == f'shape-{i}')
            tiles = {tuple(map(int, rect.get('data-cell').split(','))): rect.get('fill') for rect in panel}
            self.assertEqual(tiles.keys(), GRID)
            self.assertEqual({q for q, fill in tiles.items() if fill in ('#a8abbd', '#ff9c88', '#65dfc5')}, shape)
            self.assertEqual({q for q, fill in tiles.items() if fill == '#ffd46d'}, sealed(shape))
