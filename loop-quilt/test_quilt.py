from collections import Counter
import unittest
from xml.etree import ElementTree as ET

from quilt import COLS, ROWS, TILE, render, render_flip, weave


class QuiltTest(unittest.TestCase):
    def test_geometry_and_partition(self):
        for cols, rows in [(1, 1), (1, 5), (5, 1), (COLS, ROWS)]:
            for seed in range(20):
                with self.subTest(cols=cols, rows=rows, seed=seed):
                    tiles, ends = Counter(), Counter()
                    for closed, arcs in weave(cols, rows, seed):
                        start, stop = arcs[0][0], arcs[-1][1]
                        self.assertEqual(closed, start == stop)
                        self.assertEqual(len({a for a, _, _ in arcs}), len(arcs))
                        if not closed:
                            ends.update([start, stop])
                        for (_, b, _), (nxt, _, _) in zip(arcs, arcs[1:]):
                            self.assertEqual(b, nxt)
                        for (ax, ay), (bx, by), (cx, cy) in arcs:
                            self.assertEqual({(abs(ax-cx), abs(ay-cy)), (abs(bx-cx), abs(by-cy))}, {(1, 0), (0, 1)})
                            tiles[min(ax, bx, cx)//2, min(ay, by, cy)//2] += 1
                    self.assertEqual(tiles, {(x, y): 2 for x in range(cols) for y in range(rows)})
                    rim = {(x, y) for x in range(1, 2*cols, 2) for y in (0, 2*rows)}
                    rim |= {(x, y) for x in (0, 2*cols) for y in range(1, 2*rows, 2)}
                    self.assertEqual(ends, dict.fromkeys(rim, 1))

    def test_svg_highlight(self):
        for seed in [97, 42, -1]:
            svg = ET.fromstring(render(seed))
            paths = svg.findall('.//{http://www.w3.org/2000/svg}path')
            closed = [p for p in paths if p.get('d').endswith('Z')]
            gold = [p for p in paths if p.get('stroke') == '#ffc66d']
            self.assertEqual(sum(p.get('d').count('A') for p in paths), 2*COLS*ROWS)
            self.assertEqual(len(gold), bool(closed))
            if closed:
                self.assertIn(gold[0], closed)
                self.assertEqual(gold[0].get('d').count('A'), max(p.get('d').count('A') for p in closed))

    def test_flip_changes_exactly_two_arcs_at_one_tile(self):
        def edges(threads):
            return {(frozenset((a, b)), corner) for _, arcs in threads for a, b, corner in arcs}

        for seed in range(10):
            before = edges(weave(6, 5, seed))
            for row in range(5):
                for col in range(6):
                    with self.subTest(seed=seed, row=row, col=col):
                        after = edges(weave(6, 5, seed, (row, col)))
                        self.assertEqual(len(before - after), 2)
                        self.assertEqual(len(after - before), 2)
                        changed = {(min(ax, bx, cx)//2, min(ay, by, cy)//2)
                                   for ((ax, ay), (bx, by)), (cx, cy) in before ^ after}
                        self.assertEqual(changed, {(col, row)})

    def test_flip_svg_splits_seed_97_loop_in_half(self):
        svg = ET.fromstring(render_flip(97, 6, 9))
        ns = {'s': 'http://www.w3.org/2000/svg'}
        for panel, lengths, num_loops in [('before', [96], 10), ('after', [48, 48], 11)]:
            paths = svg.findall(f'./s:g[@id="{panel}"]/s:path', ns)
            self.assertEqual(sum(p.get('d').count('A') for p in paths), 2*COLS*ROWS)
            self.assertEqual(sum(p.get('d').endswith('Z') for p in paths), num_loops)
            bright = [p.get('d') for p in paths if p.get('stroke-width') == '5']
            self.assertTrue(all(d.endswith('Z') for d in bright))
            self.assertEqual([d.count('A') for d in bright], lengths)

    def test_labelled_swap_changes_pairings_not_loop_count(self):
        root = ET.fromstring(render_flip(97, 9, 6, label_ends=True))
        ns = {'s': 'http://www.w3.org/2000/svg'}
        rim = [(0, 7), (9, 24), (15, 24), (32, 15)]
        positions = [(str(x*TILE//2), str(y*TILE//2)) for x, y in rim]
        for name, pairs, captions in (
            ('before', ['AB', 'CD'], ['A–B: 25 arcs', 'C–D: 49 arcs']),
            ('after', ['AD', 'BC'], ['A–D: 48 arcs', 'B–C: 26 arcs']),
        ):
            panel = root.find(f'./s:g[@id="{name}"]', ns)
            paths = panel.findall('s:path', ns)
            self.assertEqual(sum(p.get('d').endswith('Z') for p in paths), 10)
            self.assertEqual(''.join(t.text for t in panel.findall('s:text', ns)), ''.join(pairs))
            dots = panel.findall('s:circle', ns)
            self.assertEqual([(d.get('cx'), d.get('cy')) for d in dots],
                             [positions['ABCD'.index(end)] for end in ''.join(pairs)])
            for path, (a, b) in zip([p for p in paths if p.get('stroke-width') == '5'], pairs, strict=True):
                commands = path.get('d').split()
                self.assertEqual((commands[0][1:], commands[1]), positions['ABCD'.index(a)])
                self.assertEqual(tuple(commands[-2:]), positions['ABCD'.index(b)])
            caption = root.findall('./s:text[s:tspan]', ns)[name == 'after']
            self.assertEqual([t.text for t in caption], captions)


if __name__ == '__main__':
    unittest.main()
