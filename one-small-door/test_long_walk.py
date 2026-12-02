"""Cross-check each shortcut by opening it and flooding the resulting graph."""
from collections import Counter
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from door import CELLS, EDGES, trees
from long_walk import leaders, options, render, survey
from whole_maze import distances


def flood_scores(edges):
    masks = [0 for _ in CELLS]
    for a, b in edges:
        masks[a] |= 1 << b
        masks[b] |= 1 << a
    total, longest = 0, 0
    for start in CELLS:
        depth, frontier = 0, 1 << start
        seen = frontier
        while seen != (1 << len(CELLS)) - 1:
            following = 0
            while frontier:
                bit = frontier & -frontier
                following |= masks[bit.bit_length() - 1]
                frontier ^= bit
            frontier = following & ~seen
            seen |= frontier
            depth += 1
            total += depth * (frontier >> start).bit_count()
        longest = max(longest, depth)
    return total, longest


class LongWalkTests(unittest.TestCase):
    def test_all_openings_and_ties(self):
        counts = Counter()
        for tree in trees():
            checked = {wall: flood_scores(tree + (wall,)) for wall in EDGES if wall not in tree}
            choices = options(tree, distances(tree))
            self.assertEqual(checked, choices)
            small_total = min(steps for steps, _ in checked.values())
            small_longest = min(walk for _, walk in checked.values())
            gaps = [walk - small_longest for steps, walk in checked.values() if steps == small_total]
            counts[min(gaps), max(gaps)] += 1
        self.assertEqual(survey()[0], counts)
        self.assertEqual(counts, {(0, 0): 2295, (0, 1): 76, (1, 1): 44})

    def test_plate_traces_two_diameter_paths(self):
        _, (tree, total, longest) = survey()
        choices = options(tree, distances(tree))
        self.assertEqual(leaders(choices), (total, longest))
        svg = '\n'.join(render()) + '\n'
        self.assertEqual(svg, Path(__file__).with_name('long-walk.svg').read_text(encoding='utf-8'))
        elements = {el.get('id'): el for el in ET.fromstring(svg).iter() if 'id' in el.attrib}
        self.assertEqual(flood_scores(tree), (286, 11))
        for x, key, wall, score in ((38, 'total', total, (200, 7)), (382, 'longest', longest, (216, 6))):
            self.assertEqual(flood_scores(tree + (wall,)), score)
            points = [tuple(map(int, point.split(','))) for point in elements[key + '-walk'].get('points').split()]
            cells = [(cy - 234)//60 * 4 + (cx - x - 30)//60 for cx, cy in points]
            self.assertEqual(len(cells), len(set(cells)))
            self.assertTrue(all(tuple(sorted(edge)) in tree + (wall,) for edge in zip(cells, cells[1:])))
            self.assertEqual(distances(tree + (wall,))[cells[0]][cells[-1]], len(cells) - 1)
            self.assertEqual(len(cells) - 1, score[1])


if __name__ == '__main__':
    unittest.main()
