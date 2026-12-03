"""Read card 02 back as a maze, independently of the generator's graph."""
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from puzzle import render

NS = {'s': 'http://www.w3.org/2000/svg'}
CELLS = [(162 + 116*x, 272 + 116*y) for y in range(3) for x in range(4)]


def midpoint(a, b):
    return tuple((x+y)//2 for x, y in zip(a, b))


def marked_cell(root, label):
    node, = [node for node in root.findall('s:text', NS) if node.text == label]
    return float(node.get('x')), float(node.get('y')) - 6


def read_maze(root):
    edges = {frozenset((a, b)) for i, a in enumerate(CELLS) for b in CELLS[i+1:]
             if sum(abs(x-y) for x, y in zip(a, b)) == 116}
    by_middle = {midpoint(*edge): edge for edge in edges}
    walls = {}
    for node in root.findall('s:line', NS):
        a, b = [tuple(int(float(node.get(f'{axis}{i}'))) for axis in 'xy') for i in (1, 2)]
        middle = midpoint(a, b)
        badge, = [text.text for text in root.findall('s:text', NS)
                  if (float(text.get('x')), float(text.get('y'))-6) == middle]
        walls[badge] = by_middle[middle]
    return edges.difference(walls.values()), walls


def distance(edges, start, exit_cell):
    reached = {start}
    for steps in range(len(CELLS)):
        if exit_cell in reached:
            return steps
        reached |= {cell for edge in edges if edge & reached for cell in edge}
    raise AssertionError('Exit is unreachable')


class PuzzleCardTests(unittest.TestCase):
    def test_printed_geometry_is_spoiler_free_and_has_the_expected_scores(self):
        card = Path(__file__).with_name('puzzle-02.svg').read_text(encoding='utf-8')
        self.assertEqual(card, '\n'.join(render(card=2)) + '\n')
        root = ET.fromstring(card)
        self.assertIsNone(root.find('s:polyline', NS))
        start, exit_cell = (marked_cell(root, label) for label in ('START', 'EXIT'))
        self.assertEqual((start, exit_cell), (CELLS[0], CELLS[-1]))
        edges, walls = read_maze(root)
        self.assertEqual(set(walls), set('ABCDEF'))
        self.assertEqual([label for label, edge in walls.items() if exit_cell in edge], ['F'])
        self.assertEqual(distance(edges, start, exit_cell), 11)
        self.assertEqual([distance(edges | {walls[label]}, start, exit_cell) for label in 'ABCDEF'],
                         [9, 5, 7, 9, 9, 7])

    def test_answer_uses_the_winning_door_and_no_other_wall(self):
        root = ET.fromstring('\n'.join(render(answer=True, card=2)))
        edges, walls = read_maze(root)
        line = root.find('s:polyline', NS)
        cells = [tuple(int(float(value)) for value in p.split(',')) for p in line.get('points').split()]
        self.assertEqual(cells[0], marked_cell(root, 'START'))
        self.assertEqual(cells[-1], marked_cell(root, 'EXIT'))
        self.assertEqual(len(cells)-1, 5)
        self.assertEqual({frozenset(pair) for pair in zip(cells, cells[1:])} - edges, {walls['B']})


if __name__ == '__main__':
    unittest.main()
