from collections import Counter, deque
from math import factorial
import unittest

from busy_tiles import finish, scores
from greedy import biggest_batches
from wider_rows import CASE, SIZES, study


def reverse_distances(size):
    """BFS from the sorted row, using rising rather than falling neighbors."""
    def parents(row, i=0):
        if i >= size - 1:
            yield row
            return
        yield from parents(row, i + 1)
        if row[i] < row[i + 1]:
            moved = row[:i] + (row[i + 1], row[i]) + row[i + 2:]
            yield from parents(moved, i + 2)

    home = tuple(range(1, size + 1))
    seen = {home: 0}
    queue = deque([home])
    while queue:
        row = queue.popleft()
        for parent in parents(row):
            if parent not in seen:
                seen[parent] = seen[row] + 1
                queue.append(parent)
    return seen


class WiderRowTests(unittest.TestCase):
    def test_exact_baseline_and_totals(self):
        combined = {6: {0: 704, 1: 16}, 7: {0: 4850, 1: 188, 2: 2},
                    8: {0: 38140, 1: 2101, 2: 79}}
        for size in SIZES:
            with self.subTest(size=size):
                results, counts = study(size)
                self.assertEqual(len(results), factorial(size))
                self.assertEqual({row: times[0] for row, times in results.items()},
                                 reverse_distances(size))
                self.assertTrue(all(sum(count.values()) == factorial(size) for count in counts))
                self.assertEqual(counts[-1], Counter(combined[size]))
                self.assertTrue(all(times[0] <= times[1] <= min(times[2:])
                                    for times in results.values()))
                if size == 7:
                    self.assertTrue(all(times[-1] == finish(row, (0, 1))
                                        for row, times in results.items()))

    def test_same_scores_different_finishes(self):
        children = sorted(biggest_batches(CASE), key=lambda c: scores(CASE, c)[1])
        self.assertEqual([scores(CASE, c) for c in children],
                         [((29, 8), (0, 3, 5)), ((29, 8), (1, 3, 5))])
        self.assertEqual([1 + finish(c, (0, 1)) for c in children], [8, 6])
        self.assertEqual(reverse_distances(7)[CASE], 6)
