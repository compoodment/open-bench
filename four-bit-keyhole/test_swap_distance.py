import unittest
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from swap_distance import distances, sheet, shortest_walk, signature, study


def walk_bits(code):
    # Start at 00000, then shift the register and append the selected bit.
    seen, word, digits = set(), 0, []
    while word not in seen:
        seen.add(word)
        digits.append(str(word >> 4))
        suffix = word & 15
        word = 2 * suffix + ((word >> 4) ^ ((code >> suffix) & 1))
    if len(seen) == 32:
        return ''.join(digits)


class SwapDistanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wheels, cls.counts, cls.route = study()

    def test_exhaustive_register_walk(self):
        # Suffixes 0000 and 1111 must both be set, or a constant word loops alone.
        independent = {}
        for middle in range(1 << 14):
            code = 0x8001 | middle << 1
            ring = walk_bits(code)
            if ring:
                independent[code] = ring
        self.assertEqual(independent, self.wheels)
        start = self.route[0]
        expected = {key: (key ^ start).bit_count() // 2 for key in independent}
        self.assertEqual(distances(start, independent), expected)
        self.assertEqual(self.counts, Counter({0: 1, 1: 34, 2: 267, 3: 700,
                                                4: 743, 5: 290, 6: 13}))

    def test_constructive_walks(self):
        start = self.route[0]
        for target in self.wheels:
            with self.subTest(target=target):
                route = shortest_walk(start, target, self.wheels)
                self.assertEqual((route[0], route[-1]), (start, target))
                self.assertEqual(2 * (len(route) - 1), (start ^ target).bit_count())
                for a, b in zip(route, route[1:]):
                    self.assertEqual((a ^ b).bit_count(), 2)
                    self.assertEqual(walk_bits(b), self.wheels[b])

    def test_seven_move_witness(self):
        start = 62721
        target = start ^ 0x7ffe
        self.assertIn(start, self.wheels)
        self.assertIn(target, self.wheels)
        self.assertEqual(len(shortest_walk(start, target, self.wheels)) - 1, 7)

    def test_artwork_round_trip(self):
        saved = Path(__file__).with_name('swap-distance.svg').read_text(encoding='utf-8')
        self.assertEqual(saved, sheet())
        root = ET.fromstring(saved)
        ns = {'s': 'http://www.w3.org/2000/svg'}
        rows = root.findall('.//s:g[@class="settings"]', ns)
        self.assertEqual(len(rows), len(self.route))
        for row, key in zip(rows, self.route):
            k = int(row.get('data-step'))
            self.assertEqual(key, self.route[k])
            joins = list(row)
            self.assertEqual(len(joins), 16)
            restored, edged, pending = 0, 0, 0
            for i, join in enumerate(joins):
                self.assertEqual(join.get('data-suffix'), f'{i:04b}')
                restored |= int(join.find('s:text', ns).text) << i
                rect = join.find('s:rect', ns)
                edged |= bool(rect.get('stroke')) << i
                pending |= (rect.get('fill') == '#f6d17b') << i
            self.assertEqual(signature(walk_bits(restored)), key)
            self.assertEqual(pending, key ^ self.route[-1])
            self.assertEqual(edged, (key ^ self.route[k-1]) if k else 0)
        bars = root.findall('.//s:rect[@class="bar"]/s:title', ns)
        self.assertEqual([b.text for b in bars], [f'{self.counts[k]} wheels' for k in range(7)])
