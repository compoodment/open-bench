from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

from same_dots import first, plate, survey


def reference(length):
    if not length:
        return 1, set()
    directions = (1, 1j, -1, -1j)
    groups = defaultdict(list)
    count = 0
    # Fix the first step; a walk cannot reverse direction without revisiting.
    for relative in product((0, -1, 1), repeat=length - 1):
        path = [0, 1]
        heading = 0
        for turn in relative:
            heading = (heading + turn) % 4
            p = path[-1] + directions[heading]
            if p in path:
                break
            path.append(p)
        else:
            count += 1
            bends = sum(t != 0 for t in relative)
            for rotation in directions:
                rotated = tuple((int(k.real), int(k.imag)) for k in (x * rotation for x in path))
                groups[rotated[-1], frozenset(rotated)].append((bends, rotated))
    pairs = {tuple(sorted((p, q))) for group in groups.values()
             for p, q in combinations(group, 2) if p[0] != q[0]}
    return 4 * count, pairs


class SameDotsTests(unittest.TestCase):
    def test_first_collision(self):
        for length in range(10):
            with self.subTest(length=length):
                count, pairs = survey(length)
                self.assertEqual((count, set(pairs)), reference(length))
                self.assertEqual(len(pairs), 64 if length == 9 else 0)
        self.assertEqual(first()[:3], (9, 16268, 64))

    def test_saved_picture(self):
        result = first()
        art = plate(result)
        self.assertEqual(art, Path(__file__).with_name('same-dots.svg').read_text(encoding='utf-8'))
        groups = ET.fromstring(art).findall('{*}g')
        self.assertEqual(len(groups), 2)
        edge_maps = []
        dot_maps = []
        for index, (group, (_, path)) in enumerate(zip(groups, result[3])):
            def decode(x, y):
                return (int(x) - 68 - 310 * index, int(y) - 156)
            dots = [decode(c.get('cx'), c.get('cy')) for c in group.findall('{*}circle')]
            left, top = map(min, zip(*path))
            self.assertEqual(dots, [(58 * (x - left), 54 * (y - top)) for x, y in path])
            dot_maps.append(set(dots))
            colors = {frozenset((decode(line.get('x1'), line.get('y1')),
                                 decode(line.get('x2'), line.get('y2')))): line.get('stroke')
                      for line in group.findall('{*}line')}
            self.assertEqual(colors.keys(), {frozenset((a, b)) for a, b in zip(dots, dots[1:])})
            edge_maps.append(colors)
        self.assertEqual(*dot_maps)
        for edge_map in edge_maps:
            self.assertEqual({edge for edge, ink in edge_map.items() if ink == '#a2988c'},
                             edge_maps[0].keys() & edge_maps[1].keys())
