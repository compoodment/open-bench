from itertools import combinations, product
import unittest
import xml.etree.ElementTree as ET

from shadows import AXIS, COMMON, DIRECTIONS, plate, profile, switch

GRID = set(product(AXIS, repeat=2))
NS = {'s': 'http://www.w3.org/2000/svg'}


def line_counts(pixels, direction):
    """Cast rays across the board, without using the generator's bin formula."""
    dx, dy = direction
    rays = []
    for x, y in sorted(GRID):
        if (x-dx, y-dy) in GRID:
            continue
        hit = 0
        while (x, y) in GRID:
            hit += (x, y) in pixels
            x, y = x+dx, y+dy
        rays.append(hit)
    return rays


def components(pixels):
    todo = set(pixels)
    sizes = []
    while todo:
        queue = [todo.pop()]
        count = 0
        while queue:
            x, y = queue.pop()
            count += 1
            for p in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if p in todo:
                    todo.remove(p)
                    queue.append(p)
        sizes.append(count)
    return sorted(sizes)


class FourShadowsTests(unittest.TestCase):
    def test_equal_ray_counts_but_different_components(self):
        plus, minus = switch()
        self.assertEqual(len(plus), 4)
        self.assertEqual(len(minus), 4)
        self.assertEqual(len(plus | minus | COMMON), 13)
        self.assertLessEqual(plus | minus | COMMON, GRID)
        a, b = plus | COMMON, minus | COMMON
        self.assertEqual(components(a), [9])
        self.assertEqual(components(b), [1, 8])
        for _, vector, normal in DIRECTIONS:
            self.assertEqual(line_counts(a, vector), line_counts(b, vector))
            self.assertEqual(profile(a, normal), profile(b, normal))

    def test_five_shared_pixels_is_minimal_for_this_switch_on_this_board(self):
        plus, minus = switch()
        allowed = sorted(GRID - plus - minus)
        for n in range(5):
            for choice in combinations(allowed, n):
                common = set(choice)
                self.assertEqual(len(components(plus | common)) == 1,
                                 len(components(minus | common)) == 1, choice)

    def test_plate_matches_model(self):
        root = ET.fromstring(plate())
        for name, pixels in zip('ab', switch()):
            group = root.find(f'.//s:g[@id="shape-{name}"]', NS)
            cells = {tuple(map(int, rect.attrib['data-cell'].split(','))): rect.attrib['data-hit']
                     for rect in group if 'data-cell' in rect.attrib}
            self.assertEqual(set(cells), GRID)
            self.assertEqual({p for p, hit in cells.items() if hit == '1'}, pixels | COMMON)
        a = switch()[0] | COMMON
        for i, (_, _, normal) in enumerate(DIRECTIONS):
            group = root.find(f'.//s:g[@id="counts-{i}"]', NS)
            self.assertEqual(tuple(int(t.text) for t in group.findall('s:text', NS)), profile(a, normal))
