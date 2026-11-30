from collections import Counter, defaultdict
import unittest
import xml.etree.ElementTree as ET

from flip_atlas import atlas, render, signature
from quilt import COLS, ROWS, weave


class AtlasTest(unittest.TestCase):
    def test_effects_match_original_tile_thread_ownership(self):
        for seed in (0, 1, 2, 13, 29, 42, 97, -1):
            threads, cells = atlas(seed)
            owners = defaultdict(list)
            for thread, (closed, arcs) in enumerate(threads):
                # The midpoint of each chord lies inside its owning tile.
                for (ax, ay), (bx, by), _ in arcs:
                    owners[(ay + by)//4, (ax + bx)//4].append((thread, closed))
            old_loops, old_pairs = signature(threads)
            for i, effect in enumerate(cells):
                tile = divmod(i, COLS)
                (a, closed_a), (b, closed_b) = owners[tile]
                expected = 'split' if a == b else 'join' if closed_a or closed_b else 'swap'
                self.assertEqual(effect, expected, (seed, tile))
                if effect == 'swap':
                    loops, pairs = signature(weave(COLS, ROWS, seed, tile))
                    self.assertEqual(loops, old_loops)
                    self.assertEqual(len(pairs - old_pairs), 2)
                    self.assertEqual(len(old_pairs - pairs), 2)

    def test_svg_has_one_labeled_cell_per_tile(self):
        root = ET.fromstring(render(97))
        groups = root.findall('.//{*}g[@data-effect]')
        effects = {(int(g.get('data-row')), int(g.get('data-col'))): g.get('data-effect') for g in groups}
        self.assertEqual(len(groups), ROWS * COLS)
        self.assertEqual(set(effects), {(row+1, col+1) for row in range(ROWS) for col in range(COLS)})
        self.assertEqual(Counter(effects.values()), {'split': 67, 'join': 86, 'swap': 39})
        self.assertEqual(effects[7, 10], 'split')
        self.assertEqual(effects[10, 7], 'swap')
        self.assertTrue(all(g.find('{*}title') is not None for g in groups))
