import unittest
from collections import Counter
from itertools import combinations

from one_flip_memory import EXAMPLE, best_two, census, orders, walk
from flat_paths import square_label


class OneFlipMemoryTests(unittest.TestCase):
    def test_independent_census(self):
        n = 5
        boards = [0]
        for row in range(n - 1):
            for col in range(n - 1):
                unit = 0b1100011 << (row*n + col)
                boards += [board ^ unit for board in boards]
        self.assertEqual(len(set(boards)), 65536)
        corners = sorted((r, c, s, t) for r, s in combinations(range(n), 2)
                         for c, t in combinations(range(n), 2) if s-r == t-c)
        masks = [sum(1 << (i*n+j) for i in (r, s) for j in (c, t))
                 for r, c, s, t in corners]
        favored = [5125, 5248000, 164000]
        indep_orders = [masks, masks[::-1], favored + [m for m in masks if m not in favored]]
        expected = [(Counter({0: 65536}), 28), (Counter({0: 65536}), 20),
                    (Counter({0: 27926, 6: 37610}), 16)]
        for (label, order), indep_order, headline in zip(orders(), indep_orders, expected, strict=True):
            with self.subTest(order=label):
                self.assertEqual(list(order), indep_order)
                # Rank all destination boards by lit count, rather than counting lit corners.
                candidates = {}
                for board in boards[1:]:
                    ranked = sorted((board ^ m for m in indep_order), key=int.bit_count)
                    self.assertLessEqual(ranked[0].bit_count(), board.bit_count())
                    candidates[board] = [d for d in ranked if d.bit_count() == ranked[0].bit_count()]
                options = best_two(boards, order)
                for start in boards:
                    trace, actual = walk(start, options)
                    board, predecessor = start, None
                    seen = {}
                    for i, visited in enumerate(trace[:-1]):
                        self.assertEqual(board, visited)
                        self.assertNotIn((board, predecessor), seen)
                        seen[board, predecessor] = i
                        tied = candidates[board]
                        dest = next((d for d in tied if d != predecessor), tied[0])
                        predecessor, board = board, dest
                    self.assertEqual(board, trace[-1])
                    self.assertEqual(actual, seen.get((board, predecessor)))
                    self.assertTrue(not board or actual is not None)
                self.assertEqual(census(boards, options), headline)

    def test_four_lamp_circuit_and_escape(self):
        order = dict(orders())['Promoted']
        prefix = order[:3]
        board = EXAMPLE
        ring = [board]
        for m in (prefix[0], prefix[1], prefix[2], prefix[1], prefix[0], prefix[2]):
            board ^= m
            ring.append(board)
        trace, repeated = walk(EXAMPLE, best_two(ring, order))
        self.assertEqual(trace, ring + ring[1:2])
        self.assertEqual(repeated, 1)
        self.assertEqual(len(set(ring)), 6)
        self.assertEqual([b.bit_count() for b in ring], [4] * 7)
        labels = {square_label(m, 5): m for m in order}
        escape = labels['B1-C2']
        middle = EXAMPLE ^ escape
        self.assertEqual(middle.bit_count(), 4)
        escape_order = [escape] + [m for m in order if m != escape]
        self.assertEqual(walk(EXAMPLE, best_two([EXAMPLE, middle], escape_order)),
                         ([EXAMPLE, middle, 0], None))
        self.assertEqual(middle, labels['A1-B2'])


if __name__ == '__main__':
    unittest.main()
