import unittest
import xml.etree.ElementTree as ET
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from pinhole import GRID, RIM, PADDING, sealed
from shadows import switch
from switch_catalog import census, extent, plate, pockets, switches
from test_shadows import components, line_counts


def neighbors(p):
    x, y = p
    return {(x-1, y), (x+1, y), (x, y-1), (x, y+1)}


def ring_first(pairs):
    """Independent check: grow connected solids outward from each pocket rim."""
    found = defaultdict(set)
    for x, y in GRID - RIM:
        point = x, y
        ring = frozenset(q for q in GRID if max(abs(x-q[0]), abs(y-q[1])) == 1)
        level = {ring}
        allowed = GRID - {point}
        for size in range(8, 13):
            for solid in level:
                for pair in pairs:
                    a, b = tuple(pair)
                    if b <= solid:
                        a, b = b, a
                    if not a <= solid or b & solid:
                        continue
                    shared = solid - a
                    other = shared | b
                    if components(other) == [size] and not sealed(other) and sealed(solid) == {point}:
                        found[pair].add(shared)
            if size < 12:
                level = {solid | {q} for solid in level
                         for q in set.union(*(neighbors(p) for p in solid)) & (allowed-solid)}
    return found


class SwitchCatalogTests(unittest.TestCase):
    def test_switches_against_row_column_rearrangements(self):
        expected = set()
        for size in range(1, 5):
            buckets = defaultdict(list)
            for cells in combinations(sorted(GRID), size):
                x, y = zip(*cells)
                buckets[(x, tuple(sorted(y)))].append(frozenset(cells))
            for bucket in buckets.values():
                diagonals = defaultdict(list)
                for shape in bucket:
                    key = (tuple(sorted(x+y for x, y in shape)), tuple(sorted(x-y for x, y in shape)))
                    diagonals[key].append(shape)
                for group in diagonals.values():
                    expected.update(frozenset((a, b)) for a, b in combinations(group, 2) if not a & b)
        actual = {frozenset(pair) for pair in switches()}
        self.assertEqual(actual, expected)
        self.assertEqual(len(actual), 15)
        for a, b in map(tuple, actual):
            for vector in ((1, 0), (0, 1), (1, 1), (1, -1)):
                self.assertEqual(line_counts(a, vector), line_counts(b, vector))

    def test_all_builds_against_connected_growth(self):
        actual = {frozenset((a, b)): pads for a, b in switches() if (pads := pockets(a, b))}
        self.assertEqual(actual, ring_first(tuple(frozenset(pair) for pair in switches())))
        self.assertIn(PADDING, actual[frozenset(switch())])
        self.assertEqual([(extent(pair), dict(counts)) for pair, counts in census()], [
            ((4, 4), {'placements': 9, 8: 48}), ((5, 5), {'placements': 4}),
            ((6, 6), {'placements': 1}), ((6, 6), {'placements': 1}),
        ])

    def test_plate_matches_catalog(self):
        svg = plate()
        self.assertEqual(svg, Path(__file__).with_name('switch-catalog.svg').read_text(encoding='utf-8'))
        panels = [node for node in ET.fromstring(svg).iter() if 'data-extent' in node.attrib]
        entries = census()
        self.assertEqual(len(panels), len(entries))
        for panel, (pair, _) in zip(panels, entries):
            tiles = {tuple(map(int, rect.get('data-cell').split(','))): rect.get('fill')
                     for rect in panel if 'data-cell' in rect.attrib}
            self.assertEqual(len(tiles), 36)
            for shape, color in zip(pair, ('#65dfc5', '#ff9c88')):
                self.assertEqual({p for p in tiles if tiles[p] == color}, set(shape))
