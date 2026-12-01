"""Verify A Spare Slot against a direct simulation of every plotted case."""

from itertools import combinations
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

from spare_slot import census, clearing_tick, gaps, inserted, render


def simulate(mask, slots):
    limit = (1 << slots) - 1
    for t in range(slots):
        ahead = (mask >> 1) | ((mask & 1) << (slots - 1))
        blocked = mask & ahead
        if not blocked:
            return t
        moving = mask ^ blocked
        mask = blocked | ((moving << 1) & limit) | (moving >> (slots - 1))
    raise AssertionError('road did not clear')


class SpareSlotTest(unittest.TestCase):
    def test_seven_to_zero_example(self):
        before = '1100101010101010'
        after = before[:1] + '0' + before[1:]
        self.assertEqual(simulate(int(before[::-1], 2), len(before)), 7)
        self.assertEqual(simulate(int(after[::-1], 2), len(after)), 0)

    def test_every_labeled_insertion(self):
        counts = [[0] * 8 for _ in range(8)]
        for cars in combinations(range(16), 8):
            mask = sum(1 << car for car in cars)
            before = simulate(mask, 16)
            road = gaps(cars, 16)
            self.assertEqual(clearing_tick(road), before)
            for i, car in enumerate(cars):
                low = (1 << (car + 1)) - 1
                longer = (mask & low) | ((mask & ~low) << 1)
                after = simulate(longer, 17)
                self.assertEqual(clearing_tick(inserted(road, i)), after)
                self.assertLessEqual(after, before)
                counts[before][after] += 1
        self.assertEqual(counts, census())
        self.assertEqual(sum(map(sum, counts)), 102_960)
        self.assertEqual(sum(sum(row[:i]) for i, row in enumerate(counts)), 43_520)

    def test_plate_matches_counts_and_sample(self):
        counts = census()
        sample = render(counts)
        self.assertEqual(sample, Path(__file__).with_name('spare-slot.svg').read_text(encoding='utf-8'))
        root = ET.fromstring(sample)
        cells = {(int(el.get('data-before')), int(el.get('data-after'))): int(el.get('data-count'))
                 for el in root.iter('{http://www.w3.org/2000/svg}rect') if el.get('class') == 'cell'}
        self.assertEqual(cells, {(i, j): n for i, row in enumerate(counts) for j, n in enumerate(row) if n})


if __name__ == '__main__':
    unittest.main()
