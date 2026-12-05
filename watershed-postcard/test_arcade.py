from collections import Counter
import re
import unittest

import arcade
import postcard


class RouteTables(unittest.TestCase):
    def test_published_rows_agree_with_forward_drop_counts(self):
        page = arcade.render()
        tables = re.findall(r'<tbody>\s*(.*?)\s*</tbody>', page, re.S)
        self.assertEqual(len(tables), len(arcade.CASES))
        for (seed, _, _), body in zip(arcade.CASES, tables):
            with self.subTest(seed=seed):
                heights = postcard.terrain(seed)
                path = postcard.trace(heights, (9, 24))
                all_paths = [postcard.trace(heights, (y, x))
                             for y, row in enumerate(heights) for x in range(len(row))]
                counts = Counter(cell for drop in all_paths for cell in drop)
                row_pattern = (r'<tr><th scope="row">(\d+)</th><td>\((\d+), (\d+)\)</td>'
                               r'<td>(\d+)</td><td>(\d+|—)</td></tr>')
                rows = body.splitlines()
                self.assertEqual(len(rows), len(path))
                for step, ((y, x), line) in enumerate(zip(path, rows)):
                    match = re.fullmatch(row_pattern, line.strip())
                    if match is None:
                        self.fail(f'Malformed row: {line}')
                    row = match.groups()
                    side = '—' if not step else str(sum(
                        (y, x) in drop[1:] and path[step - 1] not in drop for drop in all_paths
                    ))
                    self.assertEqual(row, (str(step), str(y + 1), str(x + 1), str(counts[y, x]), side))