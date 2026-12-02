from collections import Counter
from itertools import product
import unittest
import xml.etree.ElementTree as ET

import compass


def reference_steps(edges):
    """Independent coordinate simulation; rows are (source, destination) pairs."""
    passages = {frozenset(edge) for edge in edges}
    mapping = {}
    for letter, dr, dc in [('N', -1, 0), ('S', 1, 0), ('W', 0, -1), ('E', 0, 1)]:
        pairs = []
        for row, col in product(range(3), repeat=2):
            at = row * 3 + col
            r, c = row + dr, col + dc
            target = r * 3 + c
            if not (0 <= r < 3 and 0 <= c < 3 and frozenset((at, target)) in passages):
                target = at
            pairs.append((at, target))
        mapping[letter] = pairs
    return mapping


def backwards_length(mapping):
    """Grow preimages of each possible finish by prepending one command at a time."""
    level = {1 << cell for cell in range(9)}
    seen = set(level)
    depth = 0
    while level:
        if 511 in level:
            return depth
        level = {sum(1 << a for a, b in move if mask & (1 << b))
                 for mask in level for move in mapping.values()} - seen
        seen.update(level)
        depth += 1
    return None


class CompassTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = compass.survey()
        cls.pair = compass.examples(cls.rows)

    def test_census(self):
        self.assertEqual(len({r[2] for r in self.rows}), 192)
        self.assertEqual(Counter((d, n) for d, n, _, _ in self.rows), {
            (4, 5): 14, (4, 6): 2, (5, 5): 8, (5, 6): 28,
            (6, 4): 20, (6, 5): 24, (6, 7): 4, (7, 5): 48, (7, 6): 24, (8, 6): 20,
        })

    def test_all_witnesses_and_minima_independently(self):
        for diameter, length, edges, word in self.rows:
            with self.subTest(edges=edges):
                costs = [[0 if a == b else 1 if (min(a, b), max(a, b)) in edges else 99
                          for b in range(9)] for a in range(9)]
                for k, a, b in product(range(9), repeat=3):
                    costs[a][b] = min(costs[a][b], costs[a][k] + costs[k][b])
                self.assertEqual(max(map(max, costs)), diameter)
                moves = reference_steps(edges)
                dots = set(range(9))
                for letter in word:
                    dots = {b for a, b in moves[letter] if a in dots}
                self.assertEqual(len(dots), 1)
                self.assertEqual(len(word), length)
                self.assertEqual(backwards_length(moves), length)

    def test_slowest_example_needs_a_step_without_a_merge(self):
        _, length, edges, _ = self.pair[1]
        moves = reference_steps(edges)
        pauses = Counter()
        for word in product(moves, repeat=length):
            dots = set(range(9))
            pauses_here = 0
            for letter in word:
                after = {b for a, b in moves[letter] if a in dots}
                pauses_here += len(after) == len(dots)
                dots = after
            if len(dots) == 1:
                pauses[pauses_here] += 1
        self.assertEqual(pauses, {1: 12})

    def test_plate_traces(self):
        self.assertEqual([r[:2] for r in self.pair], [(6, 4), (6, 7)])
        sizes = [[len(dots) for dots in compass.trace(edges, word)] for _, _, edges, word in self.pair]
        self.assertEqual(sizes, [[9, 6, 3, 2, 1], [9, 7, 5, 4, 4, 3, 2, 1]])
        svg = ET.fromstring(compass.plate(self.pair))
        dots = svg.findall('.//{http://www.w3.org/2000/svg}circle')
        self.assertEqual(len(dots), sum(map(sum, sizes)))


if __name__ == '__main__':
    unittest.main()
