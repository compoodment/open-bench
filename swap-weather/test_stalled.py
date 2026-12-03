from itertools import combinations
import unittest
from xml.etree import ElementTree as ET

from stalled import HOME, START, svg, trace


def choices(row):
    edges = [i for i, (a, b) in enumerate(zip(row, row[1:])) if a > b]
    for size in range(1, len(edges) + 1):
        for pairs in combinations(edges, size):
            if any(b == a + 1 for a, b in zip(pairs, pairs[1:])):
                continue
            child = list(row)
            for i in pairs:
                child[i:i+2] = row[i:i+2][::-1]
            yield pairs, tuple(child)


def score(row, pairs, child, ahead):
    active = {j for i in pairs for j in (i, i + 1)}
    work = sum((i in active) + (j in active)
               for i, a in enumerate(row) for j in range(i + 1, len(row)) if a > row[j])
    width = sum(row[i] - row[i+1] for i in pairs)
    room = max((len(p) for p, _ in choices(child)), default=0) if ahead else 0
    return -len(pairs), -work, -width, -room, pairs


class StalledTests(unittest.TestCase):
    def test_trace_matches_independent_batch_enumerator(self):
        for ahead in (False, True):
            rows, batches = trace(ahead)
            self.assertEqual((rows[0], rows[-1]), (START, HOME))
            for row, child, pairs in zip(rows[:-1], rows[1:], batches, strict=True):
                self.assertEqual((pairs, child), min(choices(row), key=lambda p: score(row, *p, ahead)))

    def test_lead_and_common_tail(self):
        left, first = trace(False)
        ahead, second = trace(True)
        self.assertEqual(list(map(len, first)), [3, 2, 3, 3, 4, 3, 2, 1])
        self.assertEqual(list(map(len, second)), [3, 3, 2, 3, 2, 2, 3, 2, 1])
        self.assertEqual(left[5:], ahead[6:])
        self.assertEqual(set(left[1:5]).intersection(ahead), set())
        self.assertEqual(sum(map(len, first[:5])), 15)
        self.assertEqual(sum(map(len, second[:6])), 15)

    def test_drawn_rows_and_counts(self):
        doc = ET.fromstring(svg())
        ns = {'s': 'http://www.w3.org/2000/svg'}
        groups = iter(doc.findall('.//s:g[@data-round]', ns))
        for lookahead in (False, True):
            states, batches = trace(lookahead)
            for i, row in enumerate(states):
                group = next(groups)
                self.assertEqual(group.attrib['data-round'], str(i))
                cells = [int(e.text) for e in group.findall('s:text', ns)]
                self.assertEqual(cells, [i, *row, *([len(batches[i - 1])] if i else [])])
        self.assertIsNone(next(groups, None))
