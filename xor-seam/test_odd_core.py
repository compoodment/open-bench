from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from odd_core import from_zero, svg


def mask_history(size):
    mask = 1
    full = (1 << size) - 1
    while True:
        yield mask
        left = ((mask << 1) & full) | (mask >> (size - 1))
        right = (mask >> 1) | ((mask & 1) << (size - 1))
        mask = left ^ right


class OddCoreTest(unittest.TestCase):
    def test_exact_periods(self):
        for size in (7, 14, 28, 56):
            with self.subTest(size=size):
                seen = {}
                for tick, mask in zip(range(2 * size + 1), mask_history(size)):
                    if mask in seen:
                        self.assertEqual(tick - seen[mask], size)
                        self.assertNotEqual(mask, 0)
                        break
                    seen[mask] = tick
                else:
                    self.fail('no repeat in window')
                scale = size // 7
                rows = list(from_zero(size, 8 * scale))
                self.assertEqual(rows[scale], rows[8 * scale])

    def test_doubling_embeds_every_second_row(self):
        for size in range(3, 32):
            masks = mask_history(2 * size)
            for tick, row in enumerate(from_zero(size, 64)):
                even, odd = next(masks), next(masks)
                self.assertEqual(even, sum(int(bit) << (2*i) for i, bit in enumerate(row)), (size, tick))
                self.assertEqual(odd & sum(1 << (2*i) for i in range(size)), 0, (size, tick))

    def test_plate_matches_independent_bit_update(self):
        source = svg()
        self.assertEqual(source, Path(__file__).with_name('odd-core.svg').read_text())
        ns = {'s': 'http://www.w3.org/2000/svg'}
        root = ET.fromstring(source)
        for size, x, cell in ((7, 62, 24), (14, 277, 16), (28, 567, 8)):
            scale = size // 7
            panel = next(g for g in root.findall('.//s:g', ns) if g.get('id') == f'ring-{size}')
            rows = panel.findall('s:g', ns)
            self.assertEqual(len(rows), 8 * scale + 1)
            for tick, (group, mask) in enumerate(zip(rows, mask_history(size))):
                self.assertEqual(int(group.get('data-tick')), tick)
                self.assertEqual(group.find('s:title', ns).text, f'Tick {tick}: {mask.bit_count()} lit')
                fill = '#ffdb83' if tick in (scale, 8*scale) else '#9187d4' if tick % scale else '#75dec8'
                cells = [(int(r.get('x')), int(r.get('y')), r.get('fill')) for r in group.findall('s:rect', ns)]
                self.assertEqual(cells, [(x + i*cell + 1, 161 + tick*(48//scale), fill)
                                         for i in range(size) if mask >> i & 1])


if __name__ == '__main__':
    unittest.main()
