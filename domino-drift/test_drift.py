from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import drift


def alternate_tilings(occupied=0, pieces=()):
    """Fill in column-major order with a cell bitmask."""
    if occupied == (1 << 24) - 1:
        yield frozenset(pieces)
        return
    a = next(i for r in range(6) for i in range(r, 24, 6) if not occupied >> i & 1)
    row, col = divmod(a, 6)
    for r, c in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)):
        if 0 <= r < 4 and 0 <= c < 6 and not occupied >> (b := 6*r+c) & 1:
            yield from alternate_tilings(occupied | 1 << a | 1 << b,
                                         pieces + (tuple(sorted((a, b))),))


def alternate_graph(boards):
    adj = [set() for _ in boards]
    for (a, first), (b, second) in combinations(enumerate(boards), 2):
        lost = first - second
        if len(lost) != 2:
            continue
        cells = sorted(i for piece in lost for i in piece)
        i = cells[0]
        if cells == [i, i+1, i+6, i+7] and i % 6 != 5:
            adj[a].add(b)
            adj[b].add(a)
    return adj


def alternate_census(adj):
    groups = defaultdict(Counter)
    for start in range(len(adj)):
        frontier, seen = {start: 1}, {start}
        depth = 0
        while frontier:
            following = set().union(*(adj[a] for a in frontier)) - seen
            frontier = {b: sum(frontier.get(a, 0) for a in adj[b]) for b in following}
            seen |= following
            depth += 1
            groups[depth].update(ways for b, ways in frontier.items() if b > start)
    return {d: counts for d, counts in groups.items() if counts}


class DominoDriftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boards = drift.tilings()
        cls.adj = drift.graph(cls.boards)
        cls.groups, cls.examples = drift.census(cls.adj)

    def test_exhaustive_census(self):
        self.assertEqual(len(self.boards), 281)
        self.assertEqual(set(self.boards), set(alternate_tilings()))
        adj = alternate_graph(self.boards)
        self.assertEqual(adj, list(map(set, self.adj)))
        self.assertEqual(self.groups, alternate_census(adj))
        self.assertEqual(sum(sum(row.values()) for row in self.groups.values()), 39340)
        self.assertEqual(sum(self.groups[6].values()), 6426)
        self.assertEqual((min(self.groups[6]), max(self.groups[6])), (6, 720))

    def test_featured_flip_orders(self):
        for count in (6, 720):
            a, b = self.examples[6, count]
            _, edges = drift.corridor(self.adj, a, b)
            prefixes = {a: [()]}
            for i, j in edges:
                square = min(cell for piece in self.boards[i] - self.boards[j] for cell in piece)
                prefixes.setdefault(j, []).extend(path + (square,) for path in prefixes[i])
            observed = set(prefixes[b])
            self.assertEqual(len(observed), count)
            if count == 720:
                expected = set(permutations((0, 2, 4, 12, 14, 16)))
            else:
                expected = {(10,) + p + (9,) for p in permutations((4, 3, 16, 15))
                            if p.index(4) < p.index(3) and p.index(16) < p.index(15)}
            self.assertEqual(observed, expected)

    def test_saved_picture(self):
        svg = drift.draw(self.boards, self.adj, self.groups, self.examples)
        self.assertEqual(svg, Path(__file__).with_name('plate.svg').read_text(encoding='utf-8'))
        root = ET.fromstring(svg)
        dots = root.findall('{*}circle')
        self.assertEqual(Counter(dot.attrib['fill'] for dot in dots), {'#ffc06f': 11, '#72ded1': 64})


if __name__ == '__main__':
    unittest.main()
