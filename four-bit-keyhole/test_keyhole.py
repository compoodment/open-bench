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
