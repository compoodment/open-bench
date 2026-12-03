import itertools
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from functools import cache
from pathlib import Path

from tie_break import START, census, svg

HOME = tuple(range(1, 7))
NS = {'s': 'http://www.w3.org/2000/svg'}


def choices(row, largest_only):
    inverted = [i for i in range(5) if row[i] > row[i + 1]]
    for size in range(len(inverted), 0, -1):
        found = False
        for edges in itertools.combinations(inverted, size):
            if any(a + 1 == b for a, b in zip(edges, edges[1:])):
                continue
            found = True
            source = list(range(6))
            for i in edges:
                source[i:i+2] = [i+1, i]
            yield tuple(row[i] for i in source)
        if largest_only and found:
            break


@cache
def finish_times(row, largest_only):
    if row == HOME:
        return {0}
    return {t + 1 for child in choices(row, largest_only)
            for t in finish_times(child, largest_only)}


class TieBreakTests(unittest.TestCase):
    def test_all_starts(self):
        actual = Counter()
        for row in itertools.permutations(HOME):
            unrestricted = min(finish_times(row, False))
            allowed = finish_times(row, True)
            actual[min(allowed) - unrestricted, max(allowed) - min(allowed)] += 1
        self.assertEqual(actual, {(0, 0): 491, (0, 1): 209, (0, 2): 19, (1, 0): 1})
        self.assertEqual(census(), actual)

    def test_drawn_graph(self):
        root = ET.fromstring(svg())
        positions = {}
        for node in root.findall('.//s:g[@data-row]', NS):
            step = int(node.get('data-step'))
            label = node.find('s:text', NS)
            self.assertEqual(label.text, node.get('data-row'))
            row = tuple(map(int, label.text.split()))
            positions[step, row] = (int(label.get('x')), int(label.get('y')) - 5)
        edge_set = set()
        layer = {START}
        nodes = set()
        step = 0
        while layer:
            nodes.update((step, row) for row in layer)
            following = set()
            for row in layer:
                for child in choices(row, True):
                    a, b = positions[step, row], positions[step + 1, child]
                    edge_set.add((a[0]+48, a[1], b[0]-48, b[1]))
                    following.add(child)
            layer = following
            step += 1
        self.assertEqual(positions.keys(), nodes)
        observed = set()
        for path in root.findall('.//s:path[@stroke-width="2.5"]', NS):
            tokens = path.get('d').replace('M', '').replace('C', '').replace(',', '').split()
            observed.add(tuple(map(int, tokens[:2] + tokens[-2:])))
        self.assertEqual(observed, edge_set)
        self.assertEqual({row: finish_times(row, True) for row in choices(START, True)}, {
            (4, 6, 2, 5, 1, 3): {4}, (4, 5, 6, 2, 1, 3): {5, 6}})
        self.assertEqual(Path(__file__).with_name('tie-break.svg').read_text(), svg())
