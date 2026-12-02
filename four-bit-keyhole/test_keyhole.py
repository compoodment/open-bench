from collections import Counter
import itertools
from math import atan2, degrees, hypot
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import keyhole

NS = {'s': 'http://www.w3.org/2000/svg'}


class KeyholeTests(unittest.TestCase):
    def setUp(self):
        self.svg = ET.fromstring(keyhole.sheet())

    def test_artwork_is_reproducible(self):
        plate = Path(__file__).with_name('keyhole.svg')
        self.assertEqual(plate.read_bytes(), keyhole.sheet().encode())

    def test_mirror_census_from_edge_orders(self):
        # Each four-digit suffix has two outgoing edges, labeled by the bit
        # appended. A full tour uses both; its first choices determine it.
        tours = {}
        for order in range(0, 1 << 16, 2):  # first edge at 0000 appends 0
            vertex, used = 0, 0
            edges = []
            for _ in range(32):
                first = (order >> vertex) & 1
                edge = 2 * vertex + first
                if used & (1 << edge):
                    edge ^= 1
                if used & (1 << edge):
                    break
                used |= 1 << edge
                edges.append(edge)
                vertex = edge & 15
            if len(edges) == 32 and vertex == 0:
                digits = ''.join(str(e & 1) for e in edges)
                tours[digits[-4:] + digits[:-4]] = tuple(
                    i for i in range(16) if edges[i] ^ edges[i + 16] == 31)
        self.assertCountEqual(tours.keys(), keyhole.rings(5))
        self.assertEqual(tours, {ring: keyhole.mirror_pairs(ring) for ring in tours})
        self.assertEqual(Counter(map(len, tours.values())),
                         {0: 1622, 1: 228, 2: 68, 3: 60, 4: 26, 5: 20, 6: 20, 8: 4})
        for hits in tours.values():
            if len(hits) == 8:
                self.assertEqual(sum((i + 1) % 16 not in hits for i in hits), 1)
        self.assertEqual(tours[keyhole.mirror_ring()], tuple(range(2, 10)))

    def test_mirror_artwork_at_every_stop(self):
        plate = Path(__file__).with_name('mirror.svg')
        self.assertEqual(plate.read_bytes(), keyhole.sheet(mirror=True).encode())
        svg = ET.fromstring(plate.read_bytes())
        cut = svg.find('.//s:*[@id="wheel-cut"]', NS)
        x, y = float(cut.get('cx')), float(cut.get('cy'))
        angle = lambda dx, dy: degrees(atan2(dx, -dy)) % 360
        mask = svg.find('.//s:*[@id="mask-cut"]', NS).get('d').split()
        arcs = [i for i in range(len(mask)) if mask[i:i + 3] == ['A', '29', '29']]
        self.assertEqual(len(arcs), 2)
        notches = [(angle(float(mask[i - 2]) - x, float(mask[i - 1]) - 188),
                    angle(float(mask[i + 6]) - x, float(mask[i + 7]) - 188)) for i in arcs]
        for actual, expected in zip(reversed(notches), [(331.875, 28.125), (151.875, 208.125)]):
            for a, b in zip(actual, expected):
                self.assertAlmostEqual(a, b, places=2)
        bits = [(angle(float(d.get('x')) - x, float(d.get('y')) - y), d.text)
                for d in svg.findall('.//s:*[@class="bit"]', NS)]
        reads = []
        for stop in range(32):
            pair = []
            for start, end in reversed(notches):
                relative = sorted(((a - stop * 11.25 - start) % 360, b) for a, b in bits)
                pair.append(''.join(b for a, b in relative if a < (end - start) % 360))
            reads.append(pair)
        tops = [a for a, _ in reads]
        self.assertCountEqual(tops, map(''.join, itertools.product('01', repeat=5)))
        self.assertEqual([b for _, b in reads], tops[16:] + tops[:16])
        self.assertEqual([i for i, (a, b) in enumerate(reads[:16]) if int(a, 2) ^ int(b, 2) == 31],
                         list(range(2, 10)))

    def test_opposite_artwork_at_every_stop(self):
        plate = Path(__file__).with_name('opposite.svg')
        self.assertEqual(plate.read_bytes(), keyhole.sheet(True).encode())
        svg = ET.fromstring(plate.read_bytes())
        cut = svg.find('.//s:*[@id="wheel-cut"]', NS)
        x, y = float(cut.get('cx')), float(cut.get('cy'))
        mask_y = 188
        mask = svg.find('.//s:*[@id="mask-cut"]', NS).get('d').split()
        angle = lambda dx, dy: degrees(atan2(dx, -dy)) % 360
        notches = []
        for i, token in enumerate(mask):
            if token != 'A' or mask[i + 1:i + 6] != ['29', '29', '0', '0', '1']:
                continue
            start = float(mask[i - 2]) - x, float(mask[i - 1]) - mask_y
            end = float(mask[i + 6]) - x, float(mask[i + 7]) - mask_y
            for dx, dy in (start, end):
                self.assertAlmostEqual(hypot(dx, dy), 29, places=2)
            notches.append((angle(*start), angle(*end)))
        self.assertEqual([(round(a), round(b)) for a, b in notches], [(135, 225), (315, 45)])
        bits = [(angle(float(d.get('x')) - x, float(d.get('y')) - y), d.text)
                for d in svg.findall('.//s:*[@class="bit"]', NS)]
        words = []
        for stop in range(16):
            pair = []
            for start, end in reversed(notches):
                relative = sorted(((a - stop * 22.5 - start) % 360, b) for a, b in bits)
                pair.append(''.join(b for a, b in relative if a < (end - start) % 360))
            top, bottom = pair
            self.assertEqual(len(top), 4)
            self.assertEqual(len(bottom), 4)
            self.assertEqual(sum(a != b for a, b in zip(top, bottom)), 1)
            words.append(top)
        self.assertCountEqual(words, map(''.join, itertools.product('01', repeat=4)))

    def test_census_against_all_binary_tails(self):
        valid = {}
        for tail in itertools.product('01', repeat=12):
            ring = '0000' + ''.join(tail)
            words = [int((ring + ring[:3])[i:i + 4], 2) for i in range(16)]
            if len(set(words)) == 16:
                valid[ring] = tuple((words[i] ^ words[i + 8]).bit_count() for i in range(8))
        self.assertCountEqual(keyhole.rings(), valid.keys())
        for ring, distances in valid.items():
            self.assertEqual(keyhole.opposite_distances(ring), distances)
        self.assertEqual(Counter(d for ds in valid.values() for d in ds), {1: 56, 2: 48, 3: 24})
        self.assertEqual(sum(ds == (1,) * 8 for ds in valid.values()), 4)

    def test_all_words_through_the_printed_notch(self):
        cut = self.svg.find('.//s:circle[@id="wheel-cut"]', NS)
        x, y = float(cut.get('cx')), float(cut.get('cy'))
        mask = self.svg.find('.//s:path[@id="mask-cut"]', NS).get('d').split()
        _, right_x, right_y = mask[:3]
        left_x, left_y = mask[9:11]
        tick_paths = self.svg.findall('.//s:path[@class="tick"]', NS)
        self.assertEqual(len(tick_paths), 16)
        ticks = sorted(degrees(atan2(float(t.get('d').split()[4]) - x,
                                     y - float(t.get('d').split()[5]))) % 360
                       for t in tick_paths)
        half_notch = degrees(atan2(float(right_x) - x, 188 - float(right_y)))
        self.assertAlmostEqual(half_notch, 45, places=2)
        self.assertAlmostEqual(float(left_x) + float(right_x), 2 * x, places=3)
        self.assertAlmostEqual(float(left_y), float(right_y), places=3)
        self.assertEqual(mask[4:9], ['47', '47', '0', '1', '1'])
        self.assertEqual(mask[15:20], ['29', '29', '0', '0', '1'])

        bits = []
        for digit in self.svg.findall('.//s:text[@class="bit"]', NS):
            dx, dy = float(digit.get('x')) - x, y - float(digit.get('y'))
            self.assertAlmostEqual(hypot(dx, dy), 39, places=2)
            bits.append((degrees(atan2(dx, dy)), digit.text))
        self.assertEqual(len(bits), 16)
        words = []
        for stop in range(16):
            turn = stop * 22.5
            relative = sorted(((angle - turn + 180) % 360 - 180, bit) for angle, bit in bits)
            for edge in (-half_notch, half_notch):
                self.assertTrue(any(abs((t - turn - edge + 180) % 360 - 180) < .01
                                    for t in ticks))
            words.append(''.join(bit for angle, bit in relative if abs(angle) < half_notch))
        self.assertEqual(words[0], '0000')
        self.assertCountEqual(words, map(''.join, itertools.product('01', repeat=4)))
        self.assertTrue(all(a[1:] == b[:3] for a, b in zip(words, words[1:] + words[:1])))


if __name__ == '__main__':
    unittest.main()
