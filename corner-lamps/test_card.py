import unittest
import xml.etree.ElementTree as ET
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

    def test_plates(self):
        for answer, name in [(False, 'puzzle.svg'), (True, 'answer.svg')]:
            svg = card.draw(answer)
            self.assertEqual(Path(__file__).with_name(name).read_bytes(), svg.encode())
            root = ET.fromstring(svg)
            ns = {'s': 'http://www.w3.org/2000/svg'}
            dots = root.findall('s:circle', ns)
            if answer:
                state = card.bits(card.START)
                (route,) = card.solutions(state, 4)
                for i, square in enumerate(route):
                    state ^= card.flip(square)
                    self.assertEqual(sum(1 << j for j, dot in enumerate(dots[i*25:(i+1)*25])
                                         if dot.attrib['class'] == 'on'), state)
                self.assertEqual(state, 0)
                self.assertEqual(len(dots), 100)
            else:
                self.assertEqual(sum(1 for dot in dots if dot.attrib['class'] == 'on'), 12)
                self.assertEqual(len(dots), 125)
                self.assertEqual(root.findall('s:rect[@class="outline"]', ns), [])