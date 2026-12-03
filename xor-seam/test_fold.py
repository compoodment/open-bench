from collections import Counter
from math import comb
import unittest
import xml.etree.ElementTree as ET

from fold import DARK, ON, ORIGIN, landings, svg
from odd_core import from_zero

NS = {'s': 'http://www.w3.org/2000/svg'}


class Fold(unittest.TestCase):
    def test_votes_and_parity_against_actual_walks(self):
        for size in (31, 32, 33):
            votes = landings(size)
            history = list(from_zero(size, 31))
            counts = Counter({31 - 2 * k: comb(31, k) for k in range(32)})
            self.assertEqual(len(votes), size)
            for slot, sources in votes.items():
                folded = [d for d, n in counts.items() if d % size == slot % size and n % 2]
                self.assertCountEqual(sources, folded)
                self.assertEqual(len(sources) % 2, history[31][slot % size])
        self.assertEqual(landings(31)[0], [-31, 31])
        self.assertEqual(landings(33)[0], [])
        self.assertEqual(Counter(map(len, landings(32).values())), {0: 16, 2: 16})

    def test_artwork_votes_and_lights(self):
        root = ET.fromstring(svg())
        for size in (31, 32, 33):
            panel = root.find(f'.//s:g[@id="ring-{size}"]', NS)
            slots = panel.findall('s:g', NS)
            self.assertEqual(len(slots), size)
            self.assertEqual([int(group.get('data-slot')) for group in slots], list(landings(size)))
            for group in slots:
                slot = int(group.get('data-slot'))
                sources = [int(dot.get('data-source')) for dot in group.findall('s:circle', NS)]
                self.assertEqual(sources, landings(size)[slot])
                tile = group.find('s:rect', NS)
                fill = ON if len(sources) == 1 else DARK
                self.assertEqual(tile.get('fill'), fill)
                self.assertEqual(tile.get('stroke'), ORIGIN if slot == 0 else fill)


if __name__ == '__main__':
    unittest.main()
