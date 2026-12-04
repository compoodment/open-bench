from collections import defaultdict
from itertools import accumulate, combinations, product
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import stepping


def independent(length):
    groups = defaultdict(list)
    for heading in ((1, 1j, -1, -1j) if length else (0,)):
        for turns in product((1, 1j, -1j), repeat=max(0, length - 1)):
            directions = accumulate(turns, complex.__mul__, initial=complex(heading))
            route = tuple(accumulate(directions if length else (), initial=0j))
            dots = frozenset(route)
            if len(dots) == length + 1:
                groups[route[-1], dots].append((route, sum(t != 1 for t in turns)))
    hits = set()
    for group in groups.values():
        if len(group) < 3:
            continue
        segments = [set(map(frozenset, zip(route, route[1:]))) for route, _ in group]
        adjacency = [set() for _ in group]
        for i, j in combinations(range(len(group)), 2):
            diff = segments[i] ^ segments[j]
            # Four changed edges whose endpoints are the four corners of one cell.
            if len(diff) == 4:
                dots = set.union(*(set(edge) for edge in diff))
                x = min(p.real for p in dots)
                y = min(p.imag for p in dots)
                if dots == {complex(x + dx, y + dy) for dx in (0, 1) for dy in (0, 1)}:
                    adjacency[i].add(j)
                    adjacency[j].add(i)
        for middle, neighbors in enumerate(adjacency):
            for i, j in combinations(neighbors, 2):
                if j not in adjacency[i] and group[i][1] != group[j][1]:
                    hits.add((frozenset((group[i][0], group[j][0])), group[middle][0]))
    return sum(map(len, groups.values())), hits


class SteppingTest(unittest.TestCase):
    def test_independent_minimum_and_bridges(self):
        for n in range(12):
            with self.subTest(length=n):
                count, hits = stepping.survey(n)

                def route(routes, i):
                    return tuple(complex(x, y) for x, y in routes[i][1])

                normalized = {(frozenset((route(routes, i), route(routes, j))), route(routes, k))
                              for routes, i, k, j in hits}
                self.assertEqual(len(normalized), len(hits))
                self.assertEqual((count, normalized), independent(n))
                self.assertEqual(len(hits), 32 if n == 11 else 0)

    def test_plate_matches_the_four_route_chain(self):
        result = stepping.first()
        routes, chain = stepping.example(result[2])
        self.assertEqual(chain, (0, 1, 2))
        self.assertEqual([turns for turns, _ in routes], [4, 5, 6, 7])
        self.assertEqual(set(stepping.square_flips(routes)), {(0, 1), (0, 3), (1, 2)})
        svg = stepping.plate(result)
        self.assertEqual(svg, Path(__file__).with_name('stepping.svg').read_text(encoding='utf-8'))
        ns = {'s': 'http://www.w3.org/2000/svg'}
        for panel in ET.fromstring(svg).findall('s:g', ns):
            self.assertEqual(len(panel.findall('s:line', ns)), 11)
            self.assertEqual(len(panel.findall('s:circle', ns)), 12)
