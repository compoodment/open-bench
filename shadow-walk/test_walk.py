import itertools
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import walk


def same_shape(a, b):
    def origin(points):
        corner = complex(min(p.real for p in points), min(p.imag for p in points))
        return {p - corner for p in points}

    return any(origin([q * p for p in variant]) == origin(b)
               for variant in (a, [p.conjugate() for p in a]) for q in (1, 1j, -1, -1j))


def independent_survey(length):
    # Generate non-backtracking direction strings, then reject repeated vertices.
    groups = {}
    count = 0
    for heading in ((1, 1j, -1, -1j) if length else (0,)):
        for turns in itertools.product((1, 1j, -1j), repeat=max(0, length - 1)):
            directions = itertools.accumulate(turns, lambda a, b: a * b, initial=heading)
            path = tuple(itertools.accumulate(directions if length else (), initial=0j))
            if len(set(path)) != length + 1:
                continue
            count += 1
            key = path[-1], tuple(sorted(p.real for p in path)), tuple(sorted(p.imag for p in path))
            groups.setdefault(key, []).append((path, sum(turn != 1 for turn in turns)))
    hits = set()
    for group in groups.values():
        for (a, ta), (b, tb) in itertools.combinations(group, 2):
            if ta != tb and not same_shape(a, b):
                hits.add(frozenset((a, b)))
    return count, hits


class ShadowWalkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = walk.smallest()

    def test_exhaustive_search_against_direction_strings(self):
        for length in range(11):
            with self.subTest(length=length):
                expected_count, expected_hits = independent_survey(length)
                count, _, hits = walk.survey(length)
                actual_hits = {frozenset(tuple(complex(x, y) for x, y in path)
                                         for path, _ in pair) for _, pair in hits}
                self.assertEqual((count, actual_hits), (expected_count, expected_hits))
                self.assertEqual(len(hits), 16 if length == 10 else 0)
        self.assertEqual(self.result[:4], (10, 44100, 16, 16))

    def test_example_and_plate(self):
        _, _, _, _, (end, columns, rows), routes = self.result
        self.assertEqual(end, (-1, -1))
        self.assertEqual([bends for _, bends in routes], [7, 8])
        self.assertEqual([n for _, n in columns], [3, 4, 3, 1])
        self.assertEqual([n for _, n in rows], [2, 3, 4, 2])
        rendered = walk.plate(self.result)
        self.assertEqual(rendered, Path(__file__).with_name('plate.svg').read_text(encoding='utf-8'))
        root = ET.fromstring(rendered)
        ns = {'svg': 'http://www.w3.org/2000/svg'}
        paths = root.findall('svg:polyline', ns)
        self.assertEqual(len(paths), 2)
        for shape, (path, _) in zip(paths, routes):
            points = [tuple(map(int, point.split(','))) for point in shape.attrib['points'].split()]
            self.assertEqual(len(points), 11)
            origin_x, origin_y = points[0]
            self.assertEqual(points, [(origin_x + 52*x, origin_y + 52*y) for x, y in path])


if __name__ == '__main__':
    unittest.main()
