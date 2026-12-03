import itertools
import unittest
import xml.etree.ElementTree as ET

from mirror_gap import sheet, study


def register(key):
    """Recover a ring from its switches, or reject a short cycle."""
    word, words = 0, []
    while word not in words:
        words.append(word)
        suffix = word & 15
        digit = ((key >> suffix) & 1) ^ (word >> 4)
        word = suffix * 2 + digit
    return words if word == 0 and len(words) == 32 else []


class MirrorGapTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wheels, cls.paths = study()

    def test_all_ordered_partitions_of_differing_joins(self):
        start, target = self.paths[0][0], self.paths[0][-1]
        differing = {1 << i for i in range(16) if (start ^ target) & (1 << i)}
        self.assertEqual(len(differing), 6)
        # Six differing joins require at least three moves. In exactly three,
        # the moves must partition them into three ordered pairs.
        expected = set()
        for first in itertools.combinations(differing, 2):
            a = start ^ sum(first)
            for second in itertools.combinations(differing.difference(first), 2):
                b = a ^ sum(second)
                if register(a) and register(b):
                    expected.add((start, a, b, target))
        self.assertEqual(len(expected), 6)
        self.assertCountEqual(self.paths, expected)
        flipped = ''.join(str(1 - (v >> 4)) for v in register(start))
        target_ring = self.wheels[target]
        self.assertIn(target_ring, flipped * 2)
        for path in expected:
            self.assertEqual([sum(a ^ b == 31 for a, b in zip(words[:16], words[16:]))
                              for words in map(register, path)], [8, 0, 0, 8])

    def test_plate_shows_every_move_and_opposite(self):
        root = ET.fromstring(sheet())
        ns = {'s': 'http://www.w3.org/2000/svg'}
        cards = root.findall('.//s:g[@class="wheel"]', ns)
        self.assertCountEqual([int(el.get('data-key')) for el in cards],
                              {key for path in self.paths for key in path})
        for el in cards:
            words = register(int(el.get('data-key')))
            stops = el.findall('s:rect[@class="stop"]', ns)
            self.assertEqual([stop.get('fill') == '#ffcb75' for stop in stops],
                             [a ^ b == 31 for a, b in zip(words[:16], words[16:])])
            self.assertEqual(el.findall('s:text', ns)[-1].text,
                             ''.join(str(word >> 4) for word in words))
        moves = root.findall('.//s:path[@class="move"]', ns)
        self.assertCountEqual([(int(el.get('data-from')), int(el.get('data-to'))) for el in moves],
                              {edge for path in self.paths for edge in zip(path, path[1:])})
