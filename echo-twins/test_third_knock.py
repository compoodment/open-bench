"""Verify the third-knock plate by placing triple templates directly on the ring."""

from itertools import combinations
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

import third_knock
from test_quartets import N, NS, orbit, profile
import quartets


class ThirdKnockTest(unittest.TestCase):
    def test_plate_and_minimum_shared_key(self):
        templates = {}
        for a in range(1, N):
            for b in range(a, N):
                c = N - a - b
                if c >= b:
                    templates[(a, b, c)] = tuple(map(set, orbit((0, a, a + b))))
        self.assertEqual(len(templates), 21)
        self.assertEqual(set(third_knock.keys()), set(templates))
        data = third_knock.plate()
        self.assertEqual(data, Path(__file__).with_name('third-knock.svg').read_text(encoding='utf-8'))
        svg = ET.fromstring(data)
        counts = []
        profiles = []
        for n in range(1, 4):
            rows = svg.findall(f's:g[@data-family="{n}"]', NS)
            self.assertEqual(len(rows), 4)
            cards, patterns = [], []
            for row in rows:
                dots = row.findall('s:circle', NS)
                self.assertEqual([int(d.attrib['data-slot']) for d in dots], list(range(N)))
                p = {i for i, d in enumerate(dots) if d.attrib['data-hit'] == '1'}
                self.assertEqual(len(p), 8)
                card = {k: sum(t <= p for t in ts) for k, ts in templates.items()}
                self.assertEqual(sum(card.values()), 56)
                for equivalent in orbit(p):
                    self.assertEqual({k: third_knock.shapes(equivalent)[k] for k in card}, card)
                cells = row.findall('s:g', NS)
                keys = [tuple(map(int, cell.attrib['data-gaps'].split(','))) for cell in cells]
                self.assertEqual(tuple(keys), ((1, 1, 14), (1, 3, 12), (1, 7, 8)))
                self.assertEqual([int(cell.attrib['data-count']) for cell in cells], [card[k] for k in keys])
                for cell, key in zip(cells, keys):
                    bars = cell.findall('s:rect', NS)
                    self.assertEqual(len(bars), 5)
                    self.assertEqual(sum(bar.attrib['fill'] != quartets.REST for bar in bars), card[key])
                cards.append(card)
                patterns.append(p)
            self.assertEqual(len({profile(p) for p in patterns}), 1)
            profiles.append(profile(patterns[0]))
            self.assertEqual(len({min(orbit(p)) for p in patterns}), 4)
            counts.append(cards)
        self.assertEqual(len(set(profiles)), 3)

        def separates(key, cards):
            return len({tuple(card[k] for k in key) for card in cards}) == 4

        self.assertTrue(all(separates(keys, cards) for cards in counts))
        for size in (1, 2):
            self.assertFalse(any(all(separates(key, cards) for cards in counts)
                                 for key in combinations(templates, size)))
        for cards in counts:
            self.assertTrue(any(separates(key, cards) for key in combinations(templates, 2)))
