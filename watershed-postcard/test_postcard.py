from collections import Counter
import unittest

from postcard import (HEIGHT, WIDTH, basin_postcard, biggest_confluence, drainage, elevation_profile,
                      first_stream_tile, postcard, route, side_branches, side_catchment, terrain, trace)


class WatershedTests(unittest.TestCase):
    def test_diagonal_downhill_accumulates_and_exits(self):
        flow, outlets, sinks = route([
            [9, 9, 9, 9],
            [9, 5, 9, 9],
            [9, 9, 3, 9],
            [9, 9, 9, 0],
        ])
        self.assertEqual(flow[1, 1], 1)
        self.assertEqual(flow[2, 2], 4)  # All four interior cells drain through here.
        self.assertEqual(outlets[3, 3], 5)
        self.assertFalse(sinks)

    def test_an_equal_neighbor_is_not_downhill(self):
        _, outlets, sinks = route([[0, 0, 0], [0, 0, 0], [0, 0, 0]])
        self.assertEqual(sinks, {(1, 1): 1})
        self.assertEqual(sum(outlets.values()), 8)

    def test_rain_is_accounted_for_across_seeds(self):
        for seed in range(20):
            with self.subTest(seed=seed):
                _, outlets, sinks = route(terrain(seed))
                self.assertEqual(sum(outlets.values()) + sum(sinks.values()), WIDTH * HEIGHT)

    def test_postcards_are_repeatable_and_seed_sensitive(self):
        first = postcard(29)
        self.assertEqual(first, postcard(29))
        self.assertNotEqual(first.splitlines()[2:2 + HEIGHT], postcard(30).splitlines()[2:2 + HEIGHT])
        for line in first.splitlines()[2:2 + HEIGHT]:
            self.assertEqual(len(line), WIDTH + 2)

    def test_basin_destinations_follow_the_same_diagonal_route(self):
        _, _, _, destinations = drainage([
            [9, 9, 9, 9],
            [9, 5, 9, 9],
            [9, 9, 3, 9],
            [9, 9, 9, 0],
        ])
        self.assertEqual(destinations[1, 1], (3, 3))
        self.assertEqual(destinations[3, 3], (3, 3))
        self.assertEqual(destinations[0, 0], (0, 0))
        _, _, _, destinations = drainage([[9, 9, 9], [9, 0, 9], [9, 9, 9]])
        self.assertEqual(destinations[1, 1], (1, 1))

    def test_basin_sizes_match_terminal_flow_across_seeds(self):
        for seed in range(20):
            with self.subTest(seed=seed):
                _, outlets, sinks, destinations = drainage(terrain(seed))
                self.assertEqual(len(destinations), WIDTH * HEIGHT)
                self.assertEqual(Counter(destinations.values()), outlets | sinks)

    def test_basin_map_matches_its_legend(self):
        lines = basin_postcard(42).splitlines()
        grid = [line[1:-1] for line in lines[2:2 + HEIGHT]]
        glyphs = Counter(''.join(grid))
        entries = lines[6 + HEIGHT:]
        self.assertEqual(len(entries), 13)
        for entry in entries[:-1]:
            letter, drops, *_ = entry.split()
            row, col = map(int, entry.rsplit('(', 1)[1].rstrip(')').split(','))
            self.assertEqual(grid[row - 1][col - 1], letter.lower())
            self.assertEqual(glyphs[letter.lower()], 1)
            self.assertEqual(glyphs[letter] + 1, int(drops))
        self.assertEqual(glyphs['.'], int(entries[-1].split()[1]))

    def test_trace_tie_break_and_stops_at_edge(self):
        heights = [[9, 9, 9, 9], [9, 5, 9, 9], [9, 9, 3, 9], [9, 9, 0, 0]]
        self.assertEqual(trace(heights, (1, 1)), [(1, 1), (2, 2), (3, 2)])
        self.assertEqual(trace(heights, (3, 1)), [(3, 1)])

    def test_traces_agree_with_basins_across_seeds(self):
        for seed in range(20):
            heights = terrain(seed)
            _, _, _, destinations = drainage(heights)
            with self.subTest(seed=seed):
                for start, end in destinations.items():
                    path = trace(heights, start)
                    self.assertEqual(path[0], start)
                    self.assertEqual(path[-1], end)
                    for (y, x), (ny, nx) in zip(path, path[1:]):
                        self.assertEqual(max(abs(y - ny), abs(x - nx)), 1)
                        self.assertGreater(heights[y][x], heights[ny][nx])

    def test_overlay_marks_the_route_and_leaves_other_tiles_unchanged(self):
        seed = 42
        heights = terrain(seed)
        _, outlets, sinks, destinations = drainage(heights)
        base = postcard(seed).splitlines()
        for destination_type, glyph in [(outlets, 'X'), (sinks, 'O')]:
            start = next(cell for cell, end in destinations.items()
                         if end in destination_type and len(trace(heights, cell)) > 2)
            path = trace(heights, start)
            expected = dict.fromkeys(path[1:-1], '*')
            expected.update({start: '@', path[-1]: glyph})
            lines = postcard(seed, start).splitlines()
            for y in range(HEIGHT):
                for x in range(WIDTH):
                    self.assertEqual(lines[y + 2][x + 1], expected.get((y, x), base[y + 2][x + 1]))
        sink = next(iter(sinks))
        self.assertEqual(trace(heights, sink), [sink])
        self.assertIn('0 downhill steps to closed sink', postcard(seed, sink).splitlines()[-1])

    def test_profile_draws_every_tile_and_reports_first_biggest_drop(self):
        lines = elevation_profile([[90, 60, 55, 25]], [(0, x) for x in range(4)])
        self.assertIn('90 -> 25 (65 elevation units lost)', lines[1])
        self.assertEqual(lines[2:10], ['  |@', '  |', '  |', '  | **',
                                       '  |', '  |', '  |   v', '  +----'])
        self.assertIn('30 units on step 1', lines[-1])

    def test_profile_handles_a_drop_that_does_not_move(self):
        lines = elevation_profile([[7]], [(0, 0)])
        self.assertIn('7 -> 7 (0 elevation units lost)', lines[1])
        self.assertIn('no descent', lines[-1])

    def test_profile_appends_to_the_existing_trace(self):
        plain = postcard(42, (9, 24))
        with_profile = postcard(42, (9, 24), profile=True)
        self.assertTrue(with_profile.startswith(plain + '\n\nElevation profile'))

    def test_stream_lookup_uses_first_tile_at_threshold(self):
        path = [(0, 0), (0, 1), (0, 2), (0, 3)]
        flow = dict(zip(path, [7, 8, 12, 14]))
        self.assertEqual(first_stream_tile(path, flow, {}), (1, (0, 1)))

    def test_stream_marker_changes_only_the_first_stream_tile(self):
        start = (9, 24)
        plain = postcard(42, start).splitlines()
        marked = postcard(42, start, stream=True).splitlines()
        row, col = 13, 22
        self.assertEqual(plain[row + 1][col], '*')
        plain[row + 1] = plain[row + 1][:col] + '+' + plain[row + 1][col + 1:]
        self.assertEqual(marked[:-1], plain)
        self.assertIn('step 3 at (13, 22) [+]; 13 drops', marked[-1])

    def test_stream_at_start_or_exit_preserves_existing_marker(self):
        for start, marker, when in [((0, 12), '@', 'at the start'),
                                    ((1, 11), 'X', 'on step 1')]:
            with self.subTest(start=start):
                lines = postcard(42, start, stream=True).splitlines()
                self.assertEqual(lines[2][13], marker)
                self.assertIn(f'{when} at (1, 13) [{marker}]', lines[-1])

    def test_stream_lookup_does_not_count_a_busy_sink(self):
        lines = postcard(42, (5, 41), stream=True).splitlines()
        self.assertIn('closed sink at (7, 43)', lines[-2])
        self.assertIn('never reaches a stream', lines[-1])

    def test_confluence_excludes_local_rain_and_breaks_ties_upstream(self):
        path = [(0, x) for x in range(4)]
        self.assertEqual(biggest_confluence(path, dict(zip(path, [8, 9, 13, 17]))),
                         (2, path[2], 3))
        self.assertIsNone(biggest_confluence(path, dict(zip(path, [8, 9, 10, 11]))))
        self.assertIsNone(biggest_confluence(path[:1], {path[0]: 8}))

    def test_confluence_preserves_sink_marker(self):
        lines = postcard(42, (9, 24), stream=True, confluence=True).splitlines()
        self.assertEqual(lines[14][19], 'O')
        self.assertIn('154 drops from other branches on step 6 at (13, 19) [O]', lines[-1])
        self.assertIn('step 3 at (13, 22) [+]', lines[-2])

    def test_confluence_marks_an_interior_merge_and_can_share_stream_marker(self):
        start = (2, 11)
        lines = postcard(42, start, confluence=True).splitlines()
        self.assertEqual(lines[3][13], '!')
        combined = postcard(42, start, stream=True, confluence=True).splitlines()
        self.assertEqual(combined[3][13], '&')
        for caption in combined[-2:]:
            self.assertIn('step 1 at (2, 13) [&]', caption)

    def test_side_land_matches_forward_traces(self):
        for seed in range(20):
            heights = terrain(seed)
            flow, _, _ = route(heights)
            routes = {cell: trace(heights, cell) for cell in flow}
            merges = set()
            for path in routes.values():
                best = biggest_confluence(path, flow)
                if best is not None:
                    step, cell, joined = best
                    merges.add((cell, path[step - 1], joined))
            for cell, incoming, joined in merges:
                with self.subTest(seed=seed, merge=cell, incoming=incoming):
                    expected = {}
                    for origin, path in routes.items():
                        if origin != cell and cell in path and incoming not in path:
                            mouth = path[path.index(cell) - 1]
                            expected.setdefault(mouth, set()).add(origin)
                    self.assertEqual(side_branches(heights, cell, incoming), expected)
                    land = side_catchment(heights, cell, incoming)
                    self.assertEqual(land, set().union(*expected.values()))
                    self.assertEqual(len(land), joined)

    def test_side_land_shades_only_contributors_and_preserves_markers(self):
        for start, marker, count in [((9, 24), 'O', 154), ((2, 11), '&', None)]:
            with self.subTest(start=start):
                plain = postcard(42, start, stream=True, confluence=True).splitlines()
                shaded = postcard(42, start, stream=True, side_land=True).splitlines()
                heights = terrain(42)
                path = trace(heights, start)
                step, (y, x), joined = biggest_confluence(path, route(heights)[0])
                if count is not None:
                    self.assertEqual(joined, count)
                self.assertEqual(shaded[y + 2][x + 1], marker)
                changed = {(y, x) for y in range(HEIGHT) for x in range(WIDTH)
                           if shaded[y + 2][x + 1] != plain[y + 2][x + 1]}
                marked = {(y, x) for y in range(HEIGHT) for x in range(WIDTH)
                          if shaded[y + 2][x + 1] == '#'}
                self.assertEqual(marked, changed)
                self.assertEqual(marked, side_catchment(heights, path[step], path[step - 1]))
                self.assertEqual(len(marked), joined)
                self.assertEqual(shaded[-2], plain[-1])

    def test_side_land_without_a_merge_leaves_map_unshaded(self):
        self.assertEqual(postcard(42, (0, 0), side_land=True),
                         postcard(42, (0, 0), confluence=True))

    def test_branch_map_matches_legend_and_preserves_trace(self):
        start = (9, 24)
        plain = postcard(42, start, stream=True, confluence=True).splitlines()
        lines = postcard(42, start, stream=True, branches=True).splitlines()
        grid = [line[1:-1] for line in lines[2:2 + HEIGHT]]
        glyphs = Counter(''.join(grid))
        counts = []
        for entry in lines[len(plain) + 1:]:
            letter, drops, *_ = entry.split()
            row, col = map(int, entry.rsplit('(', 1)[1].rstrip(')').split(','))
            self.assertEqual(grid[row - 1][col - 1], letter.lower())
            self.assertEqual(glyphs[letter.lower()], 1)
            self.assertEqual(glyphs[letter] + 1, int(drops))
            counts.append(int(drops))
        self.assertGreater(len(counts), 1)
        self.assertEqual(counts, sorted(counts, reverse=True))
        self.assertEqual(sum(counts), 154)
        for y, x in trace(terrain(42), start):
            self.assertEqual(grid[y][x], plain[y + 2][x + 1])

    def test_branch_map_overrides_side_land_and_handles_no_merge(self):
        self.assertEqual(postcard(42, (9, 24), branches=True, side_land=True),
                         postcard(42, (9, 24), branches=True))
        self.assertEqual(postcard(42, (0, 0), branches=True),
                         postcard(42, (0, 0), confluence=True))


if __name__ == '__main__':
    unittest.main()
