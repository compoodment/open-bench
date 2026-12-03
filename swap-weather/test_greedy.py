import itertools
import unittest
import xml.etree.ElementTree as ET
from collections import deque
from pathlib import Path

import greedy
from test_weather import NS, distances

HOME = tuple(range(1, 7))
TRAP = (4, 6, 5, 2, 1, 3)


def legal_batches(row):
    descents = [i for i in range(len(row) - 1) if row[i] > row[i + 1]]
    for size in range(len(descents), 0, -1):
        for pairs in itertools.combinations(descents, size):
            if any(j - i == 1 for i, j in zip(pairs, pairs[1:])):
                continue
            child = list(row)
            for i in pairs:
                child[i:i + 2] = child[i:i + 2][::-1]
            yield size, tuple(child)


def largest_children(row):
    batches = list(legal_batches(row))
    return [child for size, child in batches if size == batches[0][0]]


def shortest_largest_path(start):
    queue = deque([(start, 0)])
    visited = {start}
    while queue:
        row, depth = queue.popleft()
        if row == HOME:
            return depth
        for child in largest_children(row):
            if child not in visited:
                visited.add(child)
                queue.append((child, depth + 1))
    raise AssertionError('No route to sorted')


class GreedyTests(unittest.TestCase):
    def test_only_one_start_loses_under_best_tie_breaking(self):
        optimal = distances(True)
        checked = {row: shortest_largest_path(row) for row in optimal}
        self.assertEqual(len(checked), 720)
        self.assertEqual({row: greedy.greedy_rounds(row) for row in optimal}, checked)
        self.assertEqual({row: (optimal[row], size) for row, size in checked.items()
                          if optimal[row] != size}, {TRAP: (5, 6)})

    def test_plate_routes(self):
        root = ET.fromstring(greedy.svg())
        for policy, total, first in [('biggest', 6, (4, 5, 6, 1, 2, 3)),
                                     ('optimal', 5, (4, 6, 2, 5, 1, 3))]:
            groups = root.findall(f'.//s:g[@data-route="{policy}"]', NS)
            self.assertEqual([int(g.get('data-step')) for g in groups], list(range(total + 1)))
            rows = [tuple(int(t.text) for t in g.findall('s:text', NS)) for g in groups]
            self.assertEqual((rows[0], rows[1], rows[-1]), (TRAP, first, HOME))
            sizes = []
            for before, after in zip(rows, rows[1:]):
                allowed = {child: size for size, child in legal_batches(before)}
                self.assertIn(after, allowed)
                sizes.append(allowed[after])
                if policy == 'biggest':
                    self.assertIn(after, largest_children(before))
            self.assertEqual(sum(sizes), 11)
        self.assertEqual(len(largest_children(TRAP)), 1)

    def test_saved_plate_matches_generator(self):
        self.assertEqual(Path(__file__).with_name('biggest-batch.svg').read_bytes(), greedy.svg().encode())
