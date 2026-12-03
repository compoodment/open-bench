from math import comb
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from seam import history, svg


class SeamTest(unittest.TestCase):
    def test_against_path_parity(self):
        # Count all walks with j right steps, then take parity after wrapping.
        for size in range(3, 41):
            for tick, actual in enumerate(history(size, 64)):
                counts = [0] * size
                for j in range(tick + 1):
                    counts[(size // 2 + 2 * j - tick) % size] += comb(tick, j)
                self.assertEqual(actual, tuple(n % 2 for n in counts), (size, tick))

    def test_two_outcomes(self):
        wide = list(history(32, 64))
        self.assertTrue(all(map(any, wide[:16])))
        self.assertFalse(any(map(any, wide[16:])))
        narrow = list(history(31, 32))
        self.assertEqual(len(set(narrow[:32])), 32)
        self.assertEqual(narrow[1], narrow[32])
        self.assertEqual(sum(narrow[31]), 30)

    def test_plate(self):
        source = svg()
        self.assertEqual(source, Path(__file__).with_name('seam.svg').read_text())
        plate = ET.fromstring(source)
        ns = {'s': 'http://www.w3.org/2000/svg'}
        for size in (32, 31):
            panel = plate.find(f'.//s:g[@id="ring-{size}"]', ns)
            x = int(panel.attrib['data-x'])
            rows = panel.findall('s:g', ns)
            self.assertEqual(len(rows), 33)
            for tick, (group, row) in enumerate(zip(rows, history(size, 32))):
                self.assertEqual(int(group.attrib['data-tick']), tick)
                cells = [(int(r.attrib['x']), int(r.attrib['y']))
                         for r in group.findall('s:rect', ns)]
                self.assertEqual(cells, [(x + 9*i + 1, 151 + 10*tick)
                                         for i, lit in enumerate(row) if lit])


if __name__ == '__main__':
    unittest.main()
