import unittest
import xml.etree.ElementTree as ET

from pinhole import GRID, PADDING, plate, sealed
from shadows import DIRECTIONS, profile, switch
from test_shadows import components, line_counts


class MissingMiddleTests(unittest.TestCase):
    def test_equal_counts_and_one_sealed_cell(self):
        plus, minus = switch()
        self.assertFalse(PADDING & (plus | minus))
        self.assertLessEqual(PADDING | plus | minus, GRID)
        a, b = plus | PADDING, minus | PADDING
        self.assertEqual(components(a), [12])
        self.assertEqual(components(b), [12])
        for _, vector, _ in DIRECTIONS:
            self.assertEqual(line_counts(a, vector), line_counts(b, vector))
        self.assertEqual(sealed(a), set())
        self.assertEqual(sealed(b), {(0, 1)})
        # Removing even the diagonal corner at (-1, 0) lets the air escape.
        self.assertEqual(sealed(b - {(-1, 0)}), set())

    def test_plate_matches_model(self):
        root = ET.fromstring(plate())
        for name, changed in zip('ab', switch()):
            group = next(group for group in root.iter() if group.get('id') == f'shape-{name}')
            kinds = {tuple(map(int, r.get('data-cell').split(','))): r.get('data-kind')
                     for r in group if r.get('data-cell') is not None}
            self.assertEqual(set(kinds), GRID)
            self.assertEqual({p for p in kinds if kinds[p] == 'changed'}, changed)
            self.assertEqual({p for p in kinds if kinds[p] == 'shared'}, PADDING)
            self.assertEqual({p for p in kinds if kinds[p] == 'sealed'}, sealed(changed | PADDING))
        counts = [tuple(map(int, node.text.split())) for node in root.iter() if 'data-direction' in node.attrib]
        self.assertEqual(counts, [profile(switch()[0] | PADDING, normal) for _, _, normal in DIRECTIONS])
