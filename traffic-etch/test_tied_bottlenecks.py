from collections import Counter
from itertools import combinations, combinations_with_replacement
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from spare_slot import gaps
from test_first_ledge import simulated_tick, with_space
from tied_bottlenecks import EXAMPLE, minimum_spares, render


def extra_spaces(state, positions):
    # Descending insertion order preserves the original slot indices, even
    # when the same original gap receives multiple spaces.
    for p in reversed(positions):
        state = with_space(state, p)
    return state


class TiedBottlenecksTests(unittest.TestCase):
    def test_minimum_by_simulating_all_smaller_budgets(self):
        for k in range(1, 9):
            n = 2*k
            counts = Counter()
            for cars in combinations(range(n), k):
                state = sum(1 << p for p in cars)
                before = simulated_tick(state, n)
                actual = 0
                if before:
                    for budget in range(1, k+1):
                        if any(simulated_tick(extra_spaces(state, picks), n+budget) < before
                               for picks in combinations_with_replacement(cars, budget)):
                            actual = budget
                            break
                    else:
                        self.fail(f'No improvement found for {cars}')
                self.assertEqual(minimum_spares(gaps(cars, n)), actual, cars)
                counts[actual] += 1
            if k == 8:
                self.assertEqual(counts, {0: 2, 1: 12432, 2: 400, 3: 32, 4: 4})

    def test_saved_grid(self):
        saved = Path(__file__).with_name('two-bottlenecks.svg').read_text(encoding='utf-8')
        self.assertEqual(saved, render())
        cells = ET.fromstring(saved).findall('.//*[@class="pair"]')
        self.assertEqual(len(cells), 36)
        position = 0
        cars = []
        for gap in EXAMPLE:
            cars.append(position)
            position += gap + 1
        state = sum(1 << p for p in cars)
        self.assertEqual(simulated_tick(state, position), 3)
        self.assertEqual([simulated_tick(with_space(state, p), position+1) for p in cars], [3]*8)
        winning = set()
        for cell, (i, j) in zip(cells, combinations_with_replacement(range(8), 2)):
            self.assertEqual((int(cell.get('data-a')), int(cell.get('data-b'))), (i+1, j+1))
            tick = simulated_tick(extra_spaces(state, (cars[i], cars[j])), position+2)
            self.assertEqual(int(cell.get('data-tick')), tick)
            if tick < 3:
                self.assertEqual(tick, 2)
                winning.add((i+1, j+1))
        self.assertEqual(winning, {(4, 6), (4, 7), (4, 8)})
