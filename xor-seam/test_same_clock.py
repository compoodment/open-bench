from math import comb
import unittest
import xml.etree.ElementTree as ET

from odd_core import from_zero
from same_clock import CELL, DARK, FIRST_Y, GOLD, PANELS, STEP, centered, svg

NS = {'s': 'http://www.w3.org/2000/svg'}


def walk_parity(size, tick):
    """Independent count of left/right walks from slot zero."""
    counts = [0] * size
    for left in range(tick + 1):
        counts[(tick - 2 * left) % size] += comb(tick, left)
    return tuple(bool(count % 2) for count in counts)


class SameClock(unittest.TestCase):
    def test_exact_period_and_distinct_patterns(self):
        for size in (7, 9):
            rows = list(from_zero(size, 15))
            self.assertEqual(rows, [walk_parity(size, t) for t in range(16)])
            self.assertEqual(len(set(rows[:8])), 8)
            self.assertEqual(rows[1:9], rows[8:16])
        # The first visible difference is at tick four, where +4 wraps
        # past the seam on seven slots but not on nine.
        for size, edge in ((7, 3), (9, 4)):
            row = walk_parity(size, 4)
            self.assertEqual({i for i, lit in enumerate(row) if lit}, {edge, size - edge})

    def test_opposite_landings_and_svg_cells(self):
        root = ET.fromstring(svg())
        for size, x, color in PANELS:
            ring = root.find(f'.//s:g[@id="ring-{size}"]', NS)
            landings = tuple(centered(step, size) for step in (-8, 8))
            self.assertEqual(landings, (-1, 1) if size == 7 else (1, -1))
            self.assertEqual(''.join(ring.findall('s:text', NS)[-1].itertext()),
                             '    '.join(f'{step:+d} → {slot:+d}'
                                         for step, slot in zip((-8, 8), landings)))
            for tick, group in enumerate(ring.findall('s:g', NS)):
                self.assertEqual(int(group.get('data-tick')), tick)
                cells = group.findall('s:rect', NS)
                self.assertEqual(len(cells), size)
                expected = walk_parity(size, tick)
                for slot, cell in zip(range(-(size // 2), size // 2 + 1), cells):
                    self.assertEqual(int(cell.get('x')) + 12, x + CELL * slot)
                    self.assertEqual(int(cell.get('y')) + 8, FIRST_Y + STEP * tick)
                    on_color = GOLD if tick in (1, 8) else color
                    self.assertEqual(cell.get('fill'), on_color if expected[slot % size] else DARK)
            self.assertEqual(len(ring.findall('s:g', NS)), 9)


if __name__ == '__main__':
    unittest.main()
