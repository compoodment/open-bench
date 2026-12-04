from collections import Counter
import unittest

from flat_paths import square_masks, survey
from greedy_paths import greedy_routes, path


class GreedyPathsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = survey()
        cls.moves = square_masks(5)
        cls.greedy = greedy_routes(cls.baseline, cls.moves)

    def test_forward_distance_certificate(self):
        # Independently score moves by how many of their four corners are lit.
        # Check the forward shortest-distance equation at every nonterminal
        # board. Every finite label must decrease by one along a legal edge,
        # and no route via another legal edge can give a shorter label.
        greedy = self.greedy
        self.assertEqual(greedy[0], (0, None))
        self.assertEqual(greedy.keys(), self.baseline.keys())
        for board, (distance, chosen) in greedy.items():
            if not board:
                continue
            scores = [(board & move).bit_count() for move in self.moves]
            best = max(scores)
            self.assertGreaterEqual(best, 2)
            allowed = [board ^ move for move, score in zip(self.moves, scores) if score == best]
            self.assertIn(chosen, allowed)
            self.assertEqual(greedy[chosen][0], distance - 1)
            self.assertEqual(min(greedy[dest][0] for dest in allowed), distance - 1)

    def test_penalties_and_example(self):
        self.assertEqual(Counter(distance - self.baseline[board].distance
                                 for board, (distance, _) in self.greedy.items()),
                         {0: 58840, 1: 5916, 2: 776, 3: 4})
        rows = ('..#.#', '####.', '.....', '.####', '#.#..')
        board = sum(1 << i for i, lamp in enumerate(''.join(rows)) if lamp == '#')
        self.assertEqual(self.baseline[board].distance, 4)
        self.assertEqual([b.bit_count() for b in path(self.greedy, board)],
                         [12, 8, 6, 6, 4, 4, 4, 0])
        hits = [(board & move).bit_count() for move in self.moves]
        best, = [move for move, hit in zip(self.moves, hits) if hit == max(hits)]
        self.assertEqual(self.baseline[board ^ best].distance, 5)