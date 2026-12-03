import itertools
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from mirror_detour import sheet, study
from test_mirror_gap import register


class MirrorDetourTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wheels, cls.hits, cls.path, cls.floor, cls.blocked = study()
        cls.opposites = {}
        for suffix_bits in range(1 << 14):
            key = (suffix_bits << 1) | (1 << 15) | 1
            words = register(key)
            if words:
                cls.opposites[key] = [i for i in range(16) if words[i] ^ words[i+16] == 31]

    def layers(self, floor):
        eligible = {key for key, hits in self.opposites.items() if len(hits) >= floor}
        layer = seen = {self.path[0]}
        while layer:
            yield layer
            layer = {b for b in eligible - seen if any((a ^ b).bit_count() == 2 for a in layer)}
            seen |= layer

    def test_best_floor_and_shortest_route(self):
        self.assertEqual(len(self.opposites), 2048)
        self.assertEqual(self.opposites, {key: list(hits) for key, hits in self.hits.items()})
        self.assertEqual(self.floor, 3)
        blocked = set().union(*self.layers(4))
        self.assertEqual(blocked, set(self.blocked))
        self.assertCountEqual([len(self.opposites[k]) for k in blocked], [8, 5, 4])
        self.assertNotIn(self.path[-1], blocked)
        self.assertTrue(all((a ^ b).bit_count() == 2 for a, b in itertools.combinations(blocked, 2)))
        distance = next(i for i, layer in enumerate(self.layers(3)) if self.path[-1] in layer)
        self.assertEqual(distance, len(self.path)-1)
        self.assertEqual([len(self.opposites[k]) for k in self.path], [8, 5, 3, 5, 3, 8])
        self.assertTrue(all((a ^ b).bit_count() == 2 for a, b in zip(self.path, self.path[1:])))

    def test_plate_matches_the_detour(self):
        svg = sheet()
        self.assertEqual(svg, Path(__file__).with_name('mirror-detour.svg').read_text(encoding='utf-8'))
        root = ET.fromstring(svg)
        ns = {'s': 'http://www.w3.org/2000/svg'}
        stages = root.findall('.//s:g[@class="stage"]', ns)
        self.assertEqual([int(stage.get('data-key')) for stage in stages], self.path)
        for i, stage in enumerate(stages):
            key = self.path[i]
            self.assertEqual(stage.find('s:title', ns).text, self.wheels[key])
            rects = stage.findall('s:rect[@class="stop"]', ns)
            self.assertEqual(len(rects), 16)
            self.assertEqual([j for j, r in enumerate(rects) if r.get('fill') == '#ffd279'],
                             self.opposites[key])
            text = stage.findall('s:text', ns)
            self.assertEqual(int(text[1].text), len(self.opposites[key]))
            if i:
                self.assertEqual(sum(1 << int(s, 2) for s in text[2].text.split(' · ')), key ^ self.path[i-1])
        nodes = root.findall('.//s:g[@class="blocked"]', ns)
        self.assertCountEqual([int(n.get('data-key')) for n in nodes], self.blocked)
        edges = root.findall('.//s:path[@class="edge"]', ns)
        self.assertCountEqual([(int(e.get('data-a')), int(e.get('data-b'))) for e in edges],
                              itertools.combinations(self.blocked, 2))
