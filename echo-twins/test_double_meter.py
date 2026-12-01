import itertools
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from double_meter import N, WITNESS, plate, starts, tracks


class DoubleMeterTest(unittest.TestCase):
    def test_directed_triples_and_symmetries(self):
        a, b = [even | odd for even, odd in map(tracks, (0, 2))]
        self.assertEqual((len(a), len(b)), (15, 15))
        for sign, shift in itertools.product((1, -1), range(N)):
            self.assertNotEqual({(sign * x + shift) % N for x in a}, b)

        # Instead of scanning for each template, have each hit vote for all
        # pairs of clockwise offsets to other hits, with no mirror folding.
        def ballot(hits):
            counts = dict.fromkeys(itertools.combinations(range(1, N), 2), 0)
            for anchor in hits:
                for key in itertools.combinations(sorted((x-anchor) % N for x in hits - {anchor}), 2):
                    counts[key] += 1
            return counts

        a_votes, b_votes = ballot(a), ballot(b)
        self.assertEqual(a_votes, b_votes)
        for (i, j), count in a_votes.items():
            self.assertEqual(len(starts(a, (0, i, j))), count)
            self.assertEqual(len(starts(b, (0, i, j))), count)
        self.assertEqual(starts(a, WITNESS), (0, 1))
        self.assertEqual(starts(b, WITNESS), (1,))

    def test_svg(self):
        saved = Path(__file__).with_name('double-meter.svg').read_bytes()
        self.assertEqual(saved, plate().encode())
        doc = ET.fromstring(saved)
        ns = {'s': 'http://www.w3.org/2000/svg'}
        for rhythm, shift, labels in zip(doc.findall('s:g', ns), (0, 2), ([0, 1], [1]), strict=True):
            for track, hits in zip(rhythm.findall('s:g', ns), tracks(shift), strict=True):
                dots = track.findall('s:circle', ns)
                self.assertEqual([int(dot.attrib['data-slot']) for dot in dots], list(range(N)))
                self.assertEqual({i for i, dot in enumerate(dots) if dot.attrib['r'] == '5'}, hits)
            self.assertEqual([int(path.attrib['data-start']) for path in rhythm.findall('s:path[@data-start]', ns)], labels)
