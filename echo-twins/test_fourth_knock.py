from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from fourth_knock import plate, ties, witness


def mask(hits):
    return sum(1 << i for i in hits)


def orbit(hits, n, directions=(1, -1)):
    return {mask((d * i + t) % n for i in hits) for t in range(n) for d in directions}


def template(key):
    hits = [0]
    for gap in key[:-1]:
        hits.append(hits[-1] + gap)
    return hits


def census(n):
    # Enumerate literal slot subsets. Label triple shapes by transformed bitmasks,
    # independently of the generator's gap words and hit-at-zero enumeration.
    triple_labels = {}
    for t in combinations(range(n), 3):
        if mask(t) not in triple_labels:
            transforms = orbit(t, n)
            triple_labels.update(dict.fromkeys(transforms, min(transforms)))
    result = set()
    for k in range(3, n + 1):
        seen = set()
        groups = defaultdict(list)
        for hits in combinations(range(n), k):
            if mask(hits) in seen:
                continue
            transforms = orbit(hits, n)
            seen.update(transforms)
            counts = Counter(triple_labels[mask(t)] for t in combinations(hits, 3))
            groups[tuple(sorted(counts.items()))].append(min(transforms))
        result.update((k, frozenset(group)) for group in groups.values() if len(group) > 1)
    return result


class FourthKnockTest(unittest.TestCase):
    def test_exhaustive_census(self):
        for n in range(3, 18):
            self.assertEqual(census(n), set(), f'{n} slots')
        groups = ties(18, 9)
        self.assertEqual([len(group) for group in groups], [2, 2, 2, 2])
        self.assertEqual(census(18), {(9, frozenset(min(orbit(h, 18)) for h in g)) for g in groups})

    def test_witnesses_and_direction(self):
        def oriented(hits):
            return Counter(min(orbit(t, 18, (1,))) for t in combinations(hits, 3))

        for pair in ties(18, 9):
            key, counts = witness(pair, 18)
            patterns = orbit(template(key), 18)
            self.assertEqual(counts, tuple(sum(mask(h) & p == p for p in patterns) for h in pair))
            self.assertNotEqual(*counts)
            a, b = pair
            self.assertNotEqual(oriented(a), oriented(b))
            self.assertNotEqual(oriented(a), oriented(tuple((-i) % 18 for i in b)))
            self.assertNotIn(mask(a), orbit(set(range(18)) - set(b), 18))

    def test_demo(self):
        source = plate()
        self.assertEqual(source.encode(), Path(__file__).with_name('fourth-knock.svg').read_bytes())
        root = ET.fromstring(source)
        ns = {'s': 'http://www.w3.org/2000/svg'}
        panels = root.findall('s:g', ns)
        groups = ties(18, 9)
        self.assertEqual(len(panels), len(groups))
        for panel, pair in zip(panels, groups):
            key, counts = witness(pair, 18)
            self.assertEqual(panel.attrib['data-shape'], ','.join(map(str, key)))
            rows = panel.findall('s:g', ns)
            self.assertEqual(len(rows), 2)
            for row, hits, count in zip(rows, pair, counts):
                self.assertEqual(row.attrib['data-count'], str(count))
                marks = row.findall('s:circle', ns)
                self.assertEqual([int(m.attrib['data-slot']) for m in marks], list(range(18)))
                self.assertEqual(tuple(i for i, m in enumerate(marks) if m.attrib['r'] == '5'), hits)
