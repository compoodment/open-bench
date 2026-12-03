import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from itertools import combinations
from pathlib import Path

import card


class CornerLamps(unittest.TestCase):
    def test_minimum_and_unique_set(self):
        start = card.bits(card.START)
        self.assertEqual(len(card.SQUARES), 30)
        self.assertEqual(start.bit_count(), 12)
        for length in range(4):
            self.assertEqual(list(card.solutions(start, length)), [])
        (route,) = card.solutions(start, 4)
        self.assertEqual([d for _, _, d in route], [1, 2, 3, 4])

    def test_tempting_move(self):
        start = card.bits(card.START)
        (bait,) = (s for s in card.SQUARES if card.flip(s) & start == card.flip(s))
        self.assertEqual(card.span(bait), 'D1 to E2')
        self.assertEqual(list(card.solutions(start, 4, first=bait)), [])
        self.assertEqual(len(list(card.solutions(start, 5, first=bait))), 1)

    def test_independent_coordinate_enumeration(self):
        # Infer each square from opposite corner pairs and toggle Python sets.
        cells = [(x, y) for y in range(5) for x in range(5)]
        squares = [{(a, b), (a, y), (x, b), (x, y)}
                   for (x, y), (a, b) in combinations(cells, 2) if a-x == b-y > 0]
        start = {(x, y) for x, y in cells if card.START[y][x] == '#'}
        found = []
        for k in range(5):
            for moves in combinations(squares, k):
                lights = start.copy()
                for move in moves:
                    lights.symmetric_difference_update(move)
                if not lights:
                    found.append(moves)
        (best,) = found
        (route,) = card.solutions(card.bits(card.START), 4)
        self.assertEqual(set(map(frozenset, best)), {frozenset(card.corners(s)) for s in route})

    def test_tied_openers(self):
        # Build moves from diagonals, not the generator's coordinate routines.
        grid = [(x, y) for y in range(5) for x in range(5)]
        lamps = {p for p in grid if card.TIED[p[1]][p[0]] == '#'}
        moves = {(a, b): {(x, y), (x, v), (u, y), (u, v)}
                 for a, b in combinations(grid, 2)
                 for (x, y), (u, v) in [(a, b)] if u-x == v-y > 0}
        clean = [m for m, dots in moves.items() if dots <= lamps]
        self.assertEqual(clean, [((1, 1), (2, 2)), ((1, 2), (2, 3))])
        targets = [lamps, *(lamps ^ moves[m] for m in clean)]
        matches = [[0] * 6 for _ in targets]
        for k in range(6):
            for batch in combinations(moves.values(), k):
                result = set()
                for dots in batch:
                    result ^= dots
                for target, counts in zip(targets, matches):
                    if result == target:
                        counts[k] += 1
        self.assertEqual(matches[0][:5], [0, 0, 0, 0, 1])
        self.assertEqual([next(k for k, n in enumerate(row) if n) for row in matches], [4, 4, 5])
        # Both delays are attainable without taking back the opening move.
        for first, total in [((1, 1, 1), 5), ((1, 2, 1), 6)]:
            self.assertTrue(list(card.solutions(card.bits(card.TIED), total, first)))

    def test_bright_fork(self):
        # Independently build square corners from their diagonal endpoints.
        grid = [(x, y) for y in range(5) for x in range(5)]
        lamps = {p for p in grid if card.FORK[p[1]][p[0]] == '#'}
        moves = {(x, y, u-x): {(x, y), (x, v), (u, y), (u, v)}
                 for (x, y), (u, v) in combinations(grid, 2) if u-x == v-y > 0}
        good, bad = [(0, 0, 1), (1, 0, 1)]
        self.assertEqual([s for s, dots in moves.items() if dots <= lamps], [good, bad])
        targets = {s: lamps ^ moves[s] for s in (good, bad)}
        for remaining in targets.values():
            self.assertEqual(min(len(remaining ^ dots) for dots in moves.values()), 6)
        solved = []
        continuations = {s: set() for s in targets}
        for k in range(5):
            for batch in combinations(moves, k):
                result = set()
                for s in batch:
                    result ^= moves[s]
                if result == lamps:
                    solved.append(batch)
                for s, remaining in targets.items():
                    if result == remaining:
                        continuations[s].add((k, s in batch))
        (route,) = solved
        self.assertEqual(len(route), 4)
        self.assertIn(good, route)
        self.assertNotIn(bad, route)
        self.assertEqual(min(k for k, _ in continuations[good]), 3)
        self.assertEqual(min(k for k, _ in continuations[bad]), 4)
        self.assertIn((4, False), continuations[bad])

    def test_sidestep(self):
        # Coordinate sets independently check the shortest solution and all
        # strictly descending routes, with no bound on their lengths.
        grid = [(x, y) for y in range(5) for x in range(5)]
        lamps = frozenset((x, y) for x, y in grid if card.SIDESTEP[y][x] == '#')
        moves = [frozenset(((x, y), (x, v), (u, y), (u, v)))
                 for (x, y), (u, v) in combinations(grid, 2) if u-x == v-y > 0]
        candidates = []
        for k in range(5):
            for batch in combinations(moves, k):
                result = lamps
                for move in batch:
                    result ^= move
                if not result:
                    candidates.append(batch)
        (only,) = candidates
        self.assertEqual(len(only), 4)

        state = card.bits(card.SIDESTEP)
        (route,) = card.solutions(state, 4)
        self.assertEqual(set(only), {frozenset(card.corners(s)) for s in route})
        counts = [state.bit_count()]
        for s in route:
            state ^= card.flip(s)
            counts.append(state.bit_count())
        self.assertEqual(counts, [12, 8, 8, 4, 0])

        todo, seen, dead = [lamps], {lamps}, Counter()
        while todo:
            current = todo.pop()
            children = {current ^ m for m in moves if len(current & m) > 2}
            if not children:
                dead[len(current)] += 1
            todo.extend(children - seen)
            seen.update(children)
        self.assertEqual(len(seen), 22)
        self.assertEqual(dead, {4: 6})

    def test_plates(self):
        for answer, number, name in [(False, 1, 'puzzle.svg'), (True, 1, 'answer.svg'),
                                     (False, 2, 'traps.svg'), (True, 2, 'traps-answer.svg'),
                                     (False, 3, 'fork.svg'), (True, 3, 'fork-answer.svg'),
                                     (False, 4, 'sidestep.svg'), (True, 4, 'sidestep-answer.svg')]:
            svg = card.draw(answer, number)
            self.assertEqual(Path(__file__).with_name(name).read_bytes(), svg.encode())
            root = ET.fromstring(svg)
            ns = {'s': 'http://www.w3.org/2000/svg'}
            dots = root.findall('s:circle', ns)
            state = card.bits(card.CARDS[number][1])
            groups = [sum(1 << j for j, dot in enumerate(dots[i:i+25])
                          if dot.attrib['class'] == 'on') for i in range(0, len(dots), 25)]
            if answer:
                (route,) = card.solutions(state, 4)
                self.assertEqual(len(groups), 4)
                for i, square in enumerate(route):
                    state ^= card.flip(square)
                    self.assertEqual(groups[i], state)
                self.assertEqual(state, 0)
                self.assertEqual(len(dots), 100)
            else:
                self.assertEqual(state.bit_count(), 12)
                self.assertEqual(groups, [state, 0, 0, 0, 0])
                self.assertEqual(len(dots), 125)
                self.assertEqual(root.findall('s:rect[@class="outline"]', ns), [])