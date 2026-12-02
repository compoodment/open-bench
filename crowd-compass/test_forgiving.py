import itertools
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from forgiving import SPINE, plate, rallies
from grid_study import controls, fixed_priority, moving_graph, search


class ForgivingMazeTests(unittest.TestCase):
    def test_every_moving_tie(self):
        # Independent coordinate simulator: the four vertical lanes are open,
        # but a walker can change its column only on the middle row.
        start = frozenset(itertools.product(range(4), range(3)))
        directions = dict(N=(0, -1), S=(0, 1), E=(1, 0), W=(-1, 0))

        def advance(state, dx, dy):
            return frozenset((x + dx, y + dy)
                             if 0 <= x + dx < 4 and 0 <= y + dy < 3 and (not dx or y == 1)
                             else (x, y) for x, y in state)

        live = {'': start}
        for expected_size in (8, 4, 4, 3, 2, 1):
            following = {}
            for word, state in live.items():
                choices = {letter: advance(state, *step) for letter, step in directions.items()}
                self.assertEqual(min(map(len, choices.values())), expected_size)
                following.update((word + letter, target) for letter, target in choices.items()
                                 if len(target) == expected_size and target != state)
            self.assertTrue(following)
            live = following
        expected = {'NNSEEE', 'NNSWWW', 'SSNEEE', 'SSNWWW'}
        self.assertEqual(set(live), expected)
        moves = controls(4, 3, SPINE)
        self.assertEqual(set(rallies(moves)), expected)
        self.assertEqual(len(search(moves)[0]), 6)
        _, states = search(moves, greedy=True, exhaust=True)
        results = [fixed_priority(moving_graph(moves, states), frozenset(range(12)), order)
                   for order in itertools.permutations(directions)]
        self.assertEqual({word: results.count((word, '')) for word in expected},
                         dict.fromkeys(expected, 6))

    def test_plate(self):
        generated = plate()
        self.assertEqual(generated, Path(__file__).with_name('forgiving.svg').read_text(encoding='utf-8'))
        root = ET.fromstring(generated)
        dots = root.findall('.//{http://www.w3.org/2000/svg}circle')
        self.assertEqual(len(dots), 68)
        self.assertEqual(sum(dot.get('fill') == '#ffbb77' for dot in dots), 8)


if __name__ == '__main__':
    unittest.main()
