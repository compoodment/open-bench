import unittest
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET

from next_round import CASE, capacity, finalists, study, svg
from weather import next_rows


@lru_cache(maxsize=None)
def reference(row):
    edges = [i for i in range(len(row) - 1) if row[i] > row[i + 1]]
    if not edges:
        return 0, (0, 0, 0)
    loads = dict.fromkeys(row, 0)
    for a, b in combinations(row, 2):
        if a > b:
            loads[a] += 1
            loads[b] += 1
    batches = []
    for n in range(1, len(edges) + 1):
        for pairs in combinations(edges, n):
            if any(j == i + 1 for i, j in zip(pairs, pairs[1:])):
                continue
            child = list(row)
            for i in pairs:
                child[i:i + 2] = reversed(child[i:i + 2])
            forward, times = reference(tuple(child))
            score = (n, sum(loads[row[i]] + loads[row[i + 1]] for i in pairs),
                     sum(row[i] - row[i + 1] for i in pairs))
            batches.append((score, forward, pairs, times))
    best = max(b[0] for b in batches)
    tied = [b for b in batches if b[0] == best]
    left = min(tied, key=lambda b: b[2])
    ahead = min(tied, key=lambda b: (-b[1], b[2]))
    return best[0], (1 + min(b[3][0] for b in batches), 1 + left[3][1], 1 + ahead[3][2])


class NextRoundTest(unittest.TestCase):
    def test_openings(self):
        tied = finalists(CASE, next_rows(CASE))
        self.assertEqual([(p, capacity(c)) for p, c in tied], [((0, 3, 5), 2), ((1, 3, 5), 3)])
        self.assertEqual(reference(CASE)[1], (6, 8, 6))

    def test_census(self):
        try:
            for size, wanted in ((6, {0: 714, -1: 6}), (7, {0: 4998, -1: 41, -2: 1}),
                                 (8, {0: 40035, -1: 277, -2: 7, 1: 1})):
                rows, shifts = study(size)
                self.assertEqual(shifts, wanted)
                for row, times in rows.items():
                    self.assertEqual((capacity(row), times), reference(row), row)
            self.assertEqual(rows[(7, 6, 5, 8, 1, 3, 4, 2)], (7, 8, 9))
        finally:
            reference.cache_clear()

    def test_plate(self):
        saved = Path(__file__).with_name('next-round.svg').read_text(encoding='utf-8')
        self.assertEqual(saved, svg())
        root = ET.fromstring(saved)
        grids = {int(g.get('data-size')): [int(x.text.replace(',', '')) for x in list(g)[2:]]
                 for g in root.iter() if g.get('data-size')}
        self.assertEqual(grids, {6: [6, 714, 0, 704, 710], 7: [42, 4998, 0, 4850, 4892],
                                 8: [284, 40035, 1, 38140, 38424]})
