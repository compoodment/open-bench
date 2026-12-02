import itertools
import unittest
import xml.etree.ElementTree as ET

from spine import KINK, STRAIGHT, census, outcomes, plate, winners


def coordinate_run(height, profile, priority):
    """Independent simulation: use the doorway rows directly, not the maze graph."""
    width = len(profile) + 1
    crowd = frozenset(itertools.product(range(height), range(width)))
    seen, word = {}, ''
    while len(crowd) > 1:
        if crowd in seen:
            split = seen[crowd]
            return word[:split], word[split:]
        seen[crowd] = len(word)
        candidates = {}
        for command in priority:
            target = set()
            for row, col in crowd:
                if command == 'N':
                    row = max(0, row - 1)
                elif command == 'S':
                    row = min(height - 1, row + 1)
                elif command == 'W' and col > 0 and profile[col - 1] == row:
                    col -= 1
                elif command == 'E' and col < width - 1 and profile[col] == row:
                    col += 1
                target.add((row, col))
            if target != crowd:
                candidates[command] = frozenset(target)
        command = min(candidates, key=lambda key: len(candidates[key]))
        word += command
        crowd = candidates[command]
    return word, ''


class SpineTest(unittest.TestCase):
    def test_every_profile_and_priority(self):
        for profile in itertools.product(range(3), repeat=5):
            actual = outcomes(3, profile)
            self.assertEqual(len(actual), 24)
            for order, route in actual.items():
                self.assertEqual(route, coordinate_run(3, profile, order), (profile, order))
            self.assertEqual(winners(actual) == 24, profile == STRAIGHT)
        self.assertEqual(census(3, 6), {0: 180, 2: 32, 3: 8, 4: 20, 12: 2, 24: 1})

    def test_straight_corridors(self):
        # From each vertical extreme, a priority succeeds iff that end of
        # the board is at most one row from the spine.
        for width, height in itertools.product(range(2, 7), range(2, 8)):
            for spine in range(height):
                expected = 12 * ((spine <= 1) + (height - 1 - spine <= 1))
                with self.subTest(width=width, height=height, spine=spine):
                    self.assertEqual(winners(outcomes(height, (spine,) * (width - 1))), expected)

    def test_plate_examples(self):
        self.assertIn(('NNSEEEEE', ''), outcomes(3, STRAIGHT).values())
        self.assertIn(('SSS', 'NS'), outcomes(4, STRAIGHT).values())
        self.assertIn(('NNE', 'WE'), outcomes(3, KINK).values())
        self.assertEqual(winners(outcomes(3, KINK)), 4)
        root = ET.fromstring(plate())
        self.assertEqual(len(root.findall('.//{*}circle')), 60)


if __name__ == '__main__':
    unittest.main()
