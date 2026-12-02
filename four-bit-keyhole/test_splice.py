from collections import Counter
from itertools import combinations
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from keyhole import mirror_pairs, mirror_ring, windows
from splice import A, B, alternate, cycles, sheet, tails

NS = {'s': 'http://www.w3.org/2000/svg'}


class SpliceTest(unittest.TestCase):
    def test_all_swap_pairs(self):
        words = windows(mirror_ring(), 5)
        follow = {int(word, 2): int(words[(i+1) % 32][-1])
                  for i, word in enumerate(words)}
        counts = Counter()
        for a, b in combinations(sorted(tails(words)), 2):
            switch = {int(a, 2), int(b, 2)}
            visited, v = set(), 0
            while v not in visited:
                visited.add(v)
                suffix = v & 15
                v = (suffix << 1) | (follow[v] ^ int(suffix in switch))
            self.assertEqual(v, 0)
            single = len(visited) == 32
            cuts = tails(words)
            self.assertEqual(single, alternate(cuts[a], cuts[b]))
            self.assertEqual(single, len(cycles(words, (a, b))) == 1)
            counts[single] += 1
        self.assertEqual(counts, {True: 34, False: 86})

    def test_printed_strips(self):
        saved = Path(__file__).with_name('two-swap-wheel.svg').read_text(encoding='utf-8')
        self.assertEqual(saved, sheet())
        tree = ET.fromstring(saved)
        rows = [[], [], []]
        pieces = {}
        for loop in tree.findall('.//s:g[@class="loop"]', NS):
            strip = ''
            for piece in loop.findall('s:g[@class="piece"]', NS):
                k = piece.get('data-id')
                digits = ''.join(el.text for el in piece.findall('s:text[@class="digit"]', NS))
                self.assertEqual(digits, pieces.setdefault(k, digits))
                strip += digits
            rows[int(loop.get('data-row'))].append(strip)
        self.assertEqual([[len(s) for s in row] for row in rows], [[32], [17, 15], [32]])
        reference = windows(mirror_ring(), 5)
        self.assertNotEqual(rows[0], rows[2])
        for r, row in enumerate(rows):
            self.assertCountEqual([w for s in row for w in windows(s, 5)], reference)
            exits = {w: nxt for s in row for w, nxt in zip(windows(s, 5), windows(s[1:] + s[:1], 5))}
            original = dict(zip(reference, reference[1:] + reference[:1]))
            self.assertCountEqual([w[1:] for w in reference if exits[w] != original[w]],
                                  [(), (A, A), (A, A, B, B)][r])
        self.assertEqual([len(mirror_pairs(rows[i][0])) for i in [0, 2]], [8, 0])
