import itertools
import unittest
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import grid_study as study


def independent_counts():
    """Use coordinate mazes and simulate the priority policies independently."""
    cells = {(x, y) for x in range(4) for y in range(3)}
    candidates = [(a, b) for a, b in itertools.combinations(sorted(cells), 2)
                  if sum(abs(i-j) for i, j in zip(a, b)) == 1]
    directions = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    counts = Counter()
    orders = list(itertools.permutations(range(4)))
    for corridors in itertools.combinations(candidates, 11):
        links = {a: set() for a in cells}
        for a, b in corridors:
            links[a].add(b)
            links[b].add(a)
        reached, todo = set(), [(0, 0)]
        while todo:
            point = todo.pop()
            if point not in reached:
                reached.add(point)
                todo.extend(links[point] - reached)
        if cells != reached:
            continue
        cache = {}

        def successors(state):
            if state not in cache:
                targets = []
                for dx, dy in directions:
                    dest = frozenset((x+dx, y+dy) if (x+dx, y+dy) in links[x, y]
                                     else (x, y) for x, y in state)
                    targets.append(dest)
                cache[state] = targets
            return cache[state]

        failures = 0
        for order in orders:
            state, seen = frozenset(cells), set()
            while len(state) > 1 and state not in seen:
                seen.add(state)
                targets = successors(state)
                state = min((targets[i] for i in order if targets[i] != state), key=len)
            failures += len(state) > 1
        counts[failures] += 1
    return counts


class CompassLoopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.counts = study.survey()

    def test_census(self):
        self.assertEqual(self.counts, independent_counts())
        self.assertEqual(sum(self.counts.values()), 2415)
        self.assertEqual((self.counts[0], self.counts[24]), (1, 745))

    def test_featured_loop_and_escape(self):
        moves = study.controls(4, 3, study.EXAMPLE)
        start = frozenset(range(12))
        _, states = study.search(moves, greedy=True, exhaust=True)
        graph = study.moving_graph(moves, states)
        self.assertEqual(study.fixed_priority(graph, start, 'ENWS'), ('EN', 'WE'))
        self.assertTrue(all(study.fixed_priority(graph, start, p)[1] for p in study.PRIORITIES))
        *_, a, b, again = study.walk(moves, start, 'ENWE')
        self.assertEqual(a, again)
        self.assertNotEqual(a, b)
        self.assertEqual(len(graph[b]['N']), len(graph[b]['E']))
        trace = list(study.walk(moves, b, 'NNESEE'))
        self.assertEqual([len(s) for s in trace], [5, 5, 4, 4, 3, 2, 1])
        for before, letter, after in zip(trace, 'NNESEE', trace[1:]):
            self.assertEqual(graph[before][letter], after)

    def test_saved_plate(self):
        demo = Path(__file__).with_name('compass-loop.svg').read_text(encoding='utf-8')
        self.assertEqual(study.plate(self.counts), demo)
        root = ET.fromstring(demo)
        circles = Counter(dot.get('fill') for dot in root.findall('.//{*}circle'))
        self.assertEqual(circles, {'#ffbb77': 10, '#83ead0': 24})


if __name__ == '__main__':
    unittest.main()
