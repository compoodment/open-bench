import itertools
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from functools import cache

import busy_tiles as busy
from tie_break import START
from weather import HOME, rounds


@cache
def reference_moves(row):
    inversions = {(a, b) for a, b in itertools.combinations(row, 2) if a > b}
    edges = [i for i in range(len(row) - 1) if (row[i], row[i + 1]) in inversions]
    for size in range(len(edges), 0, -1):
        moves = []
        for indices in itertools.combinations(edges, size):
            moved = {row[j] for i in indices for j in (i, i + 1)}
            if len(moved) != size * 2:
                continue
            after = list(row)
            for i in indices:
                after[i:i + 2] = after[i:i + 2][::-1]
            workload = sum((a in moved) + (b in moved) for a, b in inversions)
            width = sum(row[i] - row[i + 1] for i in indices)
            moves.append(((workload, width), tuple(after)))
        if moves:
            # Combinations are ordered leftmost first. max keeps the first tie.
            return tuple(moves)
    return ()


class BusyTilesTests(unittest.TestCase):
    def test_every_round_matches_independent_enumerator(self):
        expected = ((610, 100, 10), (663, 54, 3), (695, 24, 1), (704, 16, 0))
        for (name, policy), target in zip(busy.POLICIES, expected):
            tally = Counter()
            for start in itertools.permutations(HOME):
                row, ticks = start, 0
                while moves := reference_moves(row):
                    _, child = max(moves, key=lambda move: tuple(move[0][i] for i in policy))
                    self.assertEqual(busy.choose(row, policy), child)
                    row = child
                    ticks += 1
                self.assertEqual(row, HOME)
                self.assertEqual(busy.finish(start, policy), ticks)
                tally[ticks - rounds(start)] += 1
            self.assertEqual(tally, Counter(dict(enumerate(target))), name)

    def test_example(self):
        left = busy.choose(START, (0,))
        width = busy.choose(START, (0, 1))
        self.assertEqual(busy.scores(START, left), ((17, 3), (1, 4)))
        self.assertEqual(busy.scores(START, width), ((17, 5), (2, 4)))
        self.assertEqual((rounds(START), busy.finish(START, (0,)), busy.finish(START, (0, 1))),
                         (5, 7, 5))

    def test_plate_labels(self):
        svg = ET.fromstring(busy.svg())
        labels = [element.text for element in svg.findall('.//{*}text')]
        for name, tally in busy.census().items():
            start = labels.index(name)
            self.assertEqual(labels[start + 1:start + 4], [str(tally[i]) for i in range(3)])
        self.assertIn('Swap 6↔5 and 3↔1', labels)
        self.assertIn('Swap 5↔2 and 3↔1', labels)


if __name__ == '__main__':
    unittest.main()
