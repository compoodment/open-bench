from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import drift
import mirror
import triple


class MirrorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = triple.study()
        s = cls.result
        cls.layers, cls.edges = drift.corridor(s.adj, s.start, s.end)
        idx = {board: i for i, board in enumerate(s.boards)}
        cls.partner = {i: idx[mirror.reflected_board(s.boards[i])]
                       for layer in cls.layers for i in layer}

    def test_reverse_reflection_pairs_corridor_edges(self):
        s = self.result
        self.assertEqual(self.partner[s.start], s.end)
        edges = set(self.edges)
        for a, b in self.edges:
            reflected = self.partner[b], self.partner[a]
            self.assertIn(reflected, edges)
            self.assertNotEqual(reflected, (a, b))
            self.assertEqual(s.labels[reflected], mirror.transpose(s.labels[a, b]))
        for (_, k, _), n in s.timings.items():
            self.assertEqual(s.timings[1, 36-k, 35], n)
        self.assertEqual(s.timings[1, 18, 35], 463208204384917208)

    def test_corner_domino_rules_out_a_fixed_middle_edge(self):
        s = self.result
        middle = set(self.layers[17])
        candidates = 0
        for a, b in self.edges:
            if a not in middle or s.labels[a, b] != triple.CENTER:
                continue
            candidates += 1
            corner = next(d for d in s.boards[a] if 0 in d)
            self.assertIn(corner, s.boards[b])
            self.assertNotEqual(mirror.transpose(corner[1]), corner[1])
        self.assertGreater(candidates, 0)

    def test_drawn_routes_are_distinct_partners(self):
        s = self.result
        route = mirror.middle_route(s)
        other = mirror.mirrored_route(route, s.boards)
        self.assertNotEqual(other, route)
        self.assertEqual(mirror.mirrored_route(other, s.boards), route)
        svg = mirror.draw(s)
        self.assertEqual(svg, Path(__file__).with_name('mirror.svg').read_text(encoding='utf-8'))
        doc = ET.fromstring(svg)
        tiles = doc.findall('{*}g')
        self.assertEqual(len(tiles), 70)
        for path, group in ((route, tiles[:35]), (other, tiles[35:])):
            self.assertEqual((path[0], path[-1]), (s.start, s.end))
            labels = [s.labels[a, b] for a, b in zip(path, path[1:])]
            self.assertEqual([i for i, sq in enumerate(labels, 1) if sq == triple.CENTER], [1, 18, 35])
            self.assertEqual([int(g.get('data-square')) for g in group], labels)
            self.assertEqual([int(g.get('data-step')) for g in group], list(range(1, 36)))


if __name__ == '__main__':
    unittest.main()
