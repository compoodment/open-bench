"""Check the quartet plate against an independent enumeration of the whole ring."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

import quartets


N = 16
NS = {'s': 'http://www.w3.org/2000/svg'}


def orbit(p):
    return {tuple(sorted((sign * x + shift) % N for x in p))
            for sign in (-1, 1) for shift in range(N)}


def profile(p):
    distances = Counter((b - a) % N for a in p for b in p)
    return tuple(distances[d] for d in range(N))


class QuartetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = []
        for k in range(N + 1):
            groups, seen = defaultdict(set), set()
            for p in combinations(range(N), k):
                if p not in seen:
                    seen.update(orbit(p))
                    groups[profile(p)].add(p)
            cls.groups.append(groups)

    def test_survey_at_every_density(self):
        for k, expected in enumerate(self.groups):
            with self.subTest(hits=k):
                if k <= N // 2:
                    actual = quartets.survey(k)
                else:
                    actual = {tuple(c + N - 2 * (N - k) for c in echo):
                              [quartets.complement(p) for p in members]
                              for echo, members in quartets.survey(N - k).items()}
                self.assertEqual({e: {min(orbit(p)) for p in members}
                                  for e, members in actual.items()}, expected)
                self.assertEqual(max(map(len, expected.values())),
                                 (1, 1, 1, 1, 2, 2, 3, 3, 4)[min(k, N-k)])

    def test_plate_rows_and_bars(self):
        data = quartets.plate()
        self.assertEqual(data, Path(__file__).with_name('quartets.svg').read_text(encoding='utf-8'))
        svg = ET.fromstring(data)
        families = sorted((e, ps) for e, ps in self.groups[8].items() if len(ps) == 4)
        self.assertEqual(len(families), 3)
        self.assertEqual(len(svg.findall('s:g', NS)), 12)
        for i, (echo, expected) in enumerate(families, 1):
            actual = set()
            for pair in (1, 2):
                rows = svg.findall(f's:g[@data-family="{i}"][@data-pair="{pair}"]', NS)
                self.assertEqual(len(rows), 2)
                patterns = []
                for row in rows:
                    dots = row.findall('s:circle', NS)
                    self.assertEqual([int(dot.attrib['data-slot']) for dot in dots], list(range(N)))
                    p = tuple(j for j, dot in enumerate(dots) if dot.attrib['data-hit'] == '1')
                    patterns.append(min(orbit(p)))
                inverse = tuple(j for j in range(N) if j not in patterns[0])
                self.assertEqual(min(orbit(inverse)), patterns[1])
                actual.update(patterns)
            self.assertEqual(actual, expected)
            bars = svg.findall(f's:rect[@data-family="{i}"]', NS)
            self.assertEqual([(int(b.attrib['data-delay']), int(b.attrib['data-count']))
                              for b in bars], list(enumerate(echo[:9])))
