import unittest
from collections import Counter

from card import SQUARES, flip
from flat_paths import follow, survey


# Encode just the upper-left 4 x 4: parity fixes the right and bottom edges.
BASE = 16
LOWER_RIGHT = 1 << 24
TILES = tuple((1 << (5*r+c)) ^ (1 << (5*r+4)) ^ (1 << (20+c)) ^ LOWER_RIGHT
              for r in range(4) for c in range(4))


def compact(board):
    return sum(((board >> (5*r)) & 15) << (4*r) for r in range(4))


def expand_all():
    boards = [0]
    for mask in TILES:
        boards += [board ^ mask for board in boards]
    return boards


def layers(moves, weights=None):
    levels = [[0]]
    remaining = set(range(1, 1 << BASE))
    while levels[-1]:
        step = {board ^ move for board in levels[-1] for move in moves
                if board ^ move in remaining and
                (weights is None or weights[board ^ move] >= weights[board])}
        if not step:
            break
        levels.append(sorted(step))
        remaining.difference_update(step)
    return levels


class FlatPathsTest(unittest.TestCase):
    def test_exhaustive_with_independent_encoding_and_searches(self):
        masks = {flip(sq) for sq in SQUARES}
        moves = tuple(compact(mask) for mask in sorted(masks))
        boards = expand_all()
        weights = [board.bit_count() for board in boards]
        ordinary = layers(moves)
        monotone = layers(moves, weights)
        self.assertEqual(ordinary, monotone)
        self.assertEqual(sum(map(len, ordinary)), 1 << BASE)
        self.assertEqual(len(ordinary) - 1, 7)
        actual = survey()
        self.assertEqual(set(actual), set(boards))
        flats = {0: 0}
        for depth, layer in enumerate(monotone[1:], 1):
            previous = set(monotone[depth - 1])
            for i in layer:
                flats[i] = min(flats[j] + (weights[j] == weights[i])
                               for move in moves if (j := i ^ move) in previous
                               and weights[j] <= weights[i])
                route = actual[boards[i]]
                self.assertEqual((route.distance, route.flats), (depth, flats[i]))
                self.assertIn(boards[i] ^ route.next_board, masks)
                parent = actual[route.next_board]
                self.assertEqual(parent.distance, depth - 1)
                self.assertLessEqual(route.next_board.bit_count(), weights[i])
                self.assertEqual(parent.flats + (route.next_board.bit_count() == weights[i]), flats[i])
        self.assertEqual(Counter(flats.values()), {0: 52819, 1: 11929, 2: 764, 3: 24})

    def test_four_lamps_that_stay_lit_for_three_moves(self):
        start = (1 << 0) | (1 << 4) | (1 << 5) | (1 << 9)
        path = list(follow(survey(), start))
        self.assertEqual([board.bit_count() for board in path], [4, 4, 4, 4, 0])
