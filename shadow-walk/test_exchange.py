from collections import Counter
from itertools import combinations
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

from exchange import COLORS, catalog, footprint, plate
from same_dots import survey
from test_same_dots import reference


def segments(path):
    return {frozenset((a, b)) for a, b in zip(path, path[1:])}


def square(x, y):
    return segments([(x, y), (x+1, y), (x+1, y+1), (x, y+1), (x, y)])


def routes(start, finish, remaining):
    if start == finish:
        if not remaining:
            yield (start,)
        return
    x, y = start
    for point in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
        if point in remaining:
            for tail in routes(point, finish, remaining - {point}):
                yield (start, *tail)


class ExchangeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = catalog()

    def test_all_first_exchanges(self):
        length, count, groups, sizes = self.result
        self.assertEqual((length, count), (9, 16268))
        _, pairs = reference(length)
        self.assertEqual({pair for group in groups.values() for pair in group}, pairs)
        seen = Counter()
        for a, b in pairs:
            start, (finish, dots) = a[1][0], footprint(a[1])
            same = set(routes(start, finish, dots - {start}))
            self.assertEqual(sizes[finish, dots], 2)
            self.assertEqual(same, {a[1], b[1]})
            self.assertEqual(abs(a[0] - b[0]), 1)
            changed = segments(a[1]) ^ segments(b[1])
            xs, ys = zip(*dots)
            squares = {(x, y): square(x, y) for x in range(min(xs), max(xs))
                       for y in range(min(ys), max(ys))}
            if changed in squares.values():
                seen[2] += 1
                self.assertIn((a, b), groups[2])
            else:
                matches = [(p, q) for p, q in combinations(squares, 2)
                           if squares[p] ^ squares[q] == changed]
                self.assertEqual(len(matches), 1)
                p, q = matches[0]
                delta = sorted(abs(i-j) for i, j in zip(p, q))
                kind = {(0, 1): 3, (1, 1): 4}[tuple(delta)]
                self.assertIn((a, b), groups[kind])
                seen[kind] += 1
        self.assertEqual(seen, {2: 16, 3: 32, 4: 16})
        self.assertFalse(any(survey(n)[1] for n in range(length)))

    def test_saved_picture(self):
        art = plate(self.result)
        self.assertEqual(art, Path(__file__).with_name('exchange.svg').read_text(encoding='utf-8'))
        root = ET.fromstring(art)
        for row, (size, pairs) in enumerate(self.result[2].items()):
            pair = min(pairs)
            left, top = map(min, zip(*pair[0][1]))
            paths = [path for _, path in pair]
            a, b = map(segments, paths)
            for col in range(3):
                group = root.find(f'{{*}}g[@id="exchange-{size}-{col}"]')

                def point(x, y):
                    dx, dy = int(x) - 55 - 208*col, int(y) - 162 - 135*row
                    self.assertEqual((dx % 38, dy % 36), (0, 0))
                    return left + dx//38, top + dy//36

                rendered = {frozenset((point(e.get('x1'), e.get('y1')),
                                       point(e.get('x2'), e.get('y2')))): e.get('stroke')
                            for e in group.findall('{*}line')}
                if col == 2:
                    self.assertEqual(rendered, {**dict.fromkeys(a-b, COLORS[0]),
                                                **dict.fromkeys(b-a, COLORS[1])})
                else:
                    dots = [point(e.get('cx'), e.get('cy')) for e in group.findall('{*}circle')]
                    self.assertEqual(dots, list(paths[col]))
                    self.assertEqual(rendered.keys(), (a, b)[col])
                    self.assertEqual({edge for edge, ink in rendered.items() if ink == COLORS[col]},
                                     (a-b, b-a)[col])
