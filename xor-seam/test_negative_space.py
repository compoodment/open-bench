from math import comb
import unittest
import xml.etree.ElementTree as ET

from negative_space import CENTER, DARK, MATCH, ON, ORIGIN, PITCH, svg
from odd_core import from_zero

NS = {'s': 'http://www.w3.org/2000/svg'}


def walks(size, tick):
    counts = [0] * size
    for left in range(tick + 1):
        counts[(tick - 2 * left) % size] += comb(tick, left)
    return tuple(bool(count & 1) for count in counts)


class NegativeSpace(unittest.TestCase):
    def test_complement_then_repeat(self):
        for size in (31, 33):
            history = list(from_zero(size, 62))
            self.assertEqual(history, [walks(size, tick) for tick in range(63)])
            self.assertEqual(history[31], tuple(not bit for bit in history[0]))
            self.assertEqual(history[32], tuple(i in (1, size - 1) for i in range(size)))
            self.assertEqual(history[1:32], history[32:63])
            self.assertEqual(len(set(history[:32])), 32)

    def test_plate_encodes_the_two_inputs_and_shared_output(self):
        root = ET.fromstring(svg())
        for size, base in ((31, 170), (33, 348)):
            panel = root.find(f'.//s:g[@id="ring-{size}"]', NS)
            rows = panel.findall('s:g', NS)
            self.assertEqual([row.get('data-tick') for row in rows], ['0', '31', '32'])
            for row, offset in zip(rows, (0, 33, 83)):
                tick = int(row.get('data-tick'))
                expected = walks(size, tick)
                cells = row.findall('s:rect', NS)
                self.assertEqual(len(cells), size)
                for slot, rect in zip(range(-(size // 2), size // 2 + 1), cells):
                    self.assertEqual(int(rect.get('x')) + 6, CENTER + slot * PITCH)
                    self.assertEqual(int(rect.get('y')) + 8, base + offset)
                    fill = (MATCH if tick == 32 else ON) if expected[slot % size] else DARK
                    self.assertEqual(rect.get('fill'), fill)
                    self.assertEqual(rect.get('stroke'), ORIGIN if slot == 0 else fill)


if __name__ == '__main__':
    unittest.main()
