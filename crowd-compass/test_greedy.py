import itertools
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from compass import mazes
from greedy import greedy_rally, plate, study


def independent_moves(edges):
    walls = {frozenset(edge) for edge in edges}
    result = []
    for dx, dy in [(0, -1), (1, 0), (0, 1), (-1, 0)]:
        table = []
        for cell in range(9):
            x, y = (cell % 3) + dx, (cell // 3) + dy
            target = 3 * y + x
            table.append(target if 0 <= x < 3 and 0 <= y < 3
                         and frozenset((cell, target)) in walls else cell)
        result.append(table)
    return result


def reference_lengths(tables):
    # Layered search with ordered walkers (those starting in different places
    # retain their identities even after a merge).
    def length(greedy):
        start = tuple(range(9))
        seen = set()
        layer = {start}
        steps = 0
        while layer:
            if any(len(set(state)) == 1 for state in layer):
                return steps
            seen.update(layer)
            nxt = set()
            for state in layer:
                options = [tuple(table[cell] for cell in state) for table in tables]
                sizes = [len(set(option)) for option in options]
                nxt.update(option for size, option in zip(sizes, options)
                           if not greedy or size == min(sizes))
            layer = nxt - seen
            steps += 1
        return None
    return length(False), length(True)


class GreedyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.census, cls.featured = study()

    def test_census_against_ordered_walkers(self):
        counts = {}
        for edges, _ in mazes():
            a, b = reference_lengths(independent_moves(edges))
            self.assertIsNotNone(b)
            self.assertEqual(len(greedy_rally(edges)), b)
            counts[b - a] = counts.get(b - a, 0) + 1
        self.assertEqual(counts, {0: 118, 1: 56, 2: 18})
        self.assertEqual(self.census, counts)

    def test_every_shortest_rally_breaks_the_rule(self):
        edges, optimal, greedy = self.featured
        tables = independent_moves(edges)
        winners = {}
        for word in itertools.product(range(4), repeat=len(optimal)):
            crowd = set(range(9))
            misses = []
            for step, move in enumerate(word, 1):
                options = [{table[cell] for cell in crowd} for table in tables]
                if len(options[move]) > min(map(len, options)):
                    misses.append(step)
                crowd = options[move]
            if len(crowd) == 1:
                winners[''.join('NESW'[i] for i in word)] = misses
        self.assertEqual(winners, {'NWNNW': [2], 'WNNEE': [1],
                                   'WNNWW': [1], 'WNWNW': [1, 3]})
        self.assertEqual((optimal, greedy), ('NWNNW', 'NNEEWNN'))

    def test_plate_matches_sample(self):
        svg = plate(self.census, self.featured)
        self.assertEqual(svg, Path(__file__).with_name('greedy.svg').read_text(encoding='utf-8'))
        circles = ET.fromstring(svg).findall('.//{*}circle')
        for word, y in zip(self.featured[1:], (150, 299)):
            tables = independent_moves(self.featured[0])
            crowd = set(range(9))
            for i, letter in enumerate(' ' + word):
                if i:
                    crowd = {tables['NESW'.index(letter)][cell] for cell in crowd}
                x = 30 + 106 * i
                actual = {(int(c.attrib['cx']), int(c.attrib['cy'])) for c in circles
                          if x < int(c.attrib['cx']) < x + 66
                          and y < int(c.attrib['cy']) < y + 66}
                expected = {(x + 11 + 22 * (cell % 3), y + 11 + 22 * (cell // 3))
                            for cell in crowd}
                self.assertEqual(actual, expected)
