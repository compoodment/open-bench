"""Draw two rallies in the same maze, with and without a greedy rule."""

import argparse
from collections import Counter, deque

from compass import CELLS, EDGES, controls, survey, trace


def choices(moves, crowd):
    return {letter: frozenset(move[cell] for cell in crowd)
            for letter, move in moves.items()}


def greedy_rally(edges):
    """Shortest rally that always leaves as few groups as possible this turn."""
    moves = controls(edges)
    start = frozenset(CELLS)
    todo = deque([(start, '')])
    seen = {start}
    while todo:
        crowd, word = todo.popleft()
        if len(crowd) == 1:
            return word
        options = choices(moves, crowd)
        best = min(map(len, options.values()))
        for letter, after in options.items():
            if len(after) == best and after not in seen:
                seen.add(after)
                todo.append((after, word + letter))
    return None


def study():
    census = Counter()
    featured = None
    max_gap = -1
    for _, length, edges, optimal in survey():
        greedy = greedy_rally(edges)
        gap = None if greedy is None else len(greedy) - length
        census[gap] += 1
        if gap is not None and gap > max_gap:
            featured = edges, optimal, greedy
            max_gap = gap
    return census, featured


def board(edges, crowd, x, y, color):
    yield f'<rect x="{x}" y="{y}" width="66" height="66" rx="1" fill="#292d43" stroke="#aaa8bb" stroke-width="2"/>'
    for a, b in EDGES:
        if (a, b) not in edges:
            cx, cy = x + 22 * (a % 3), y + 22 * (a // 3)
            if b == a + 1:
                cx += 22
                dx, dy = 0, 22
            else:
                cy += 22
                dx, dy = 22, 0
            yield f'<path d="M{cx} {cy}l{dx} {dy}" stroke="#aaa8bb" stroke-width="2"/>'
    for cell in sorted(crowd):
        cx, cy = x + 11 + 22 * (cell % 3), y + 11 + 22 * (cell // 3)
        yield f'<circle cx="{cx}" cy="{cy}" r="5" fill="{color}"/>'


def plate(census, featured):
    edges, optimal, greedy = featured
    split = next(i for i, (a, b) in enumerate(zip(optimal, greedy), 1) if a != b)
    labels = {'N': 'North', 'E': 'East', 'S': 'South', 'W': 'West'}
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="486" viewBox="0 0 880 486" role="img" aria-labelledby="title desc">',
           '<title id="title">The Greedy Detour</title>',
           '<desc id="desc">The same maze twice. Reducing the crowd to four groups instead of five on turn two leads to a longer rally.</desc>',
           '<rect width="880" height="486" fill="#191b2c"/>',
           '<g fill="#f2eadc" font-family="sans-serif">',
           '<text x="28" y="54" font-size="36" font-weight="bold">The Greedy Detour</text>',
           '<text x="29" y="83" font-size="16">Fewer groups now can mean more commands later.</text>']
    for word, y, color, label in [(optimal, 150, '#80e7c7', 'Shortest possible'),
                                  (greedy, 299, '#ffb976', 'Best with the greedy rule')]:
        out.append(f'<text x="29" y="{y-22}" font-size="20" fill="{color}">{label} · {len(word)} commands</text>')
        for i, crowd in enumerate(trace(edges, word)):
            x = 30 + 106 * i
            cmd = labels[word[i-1]] if i else 'Start'
            if i == split:
                out.append(f'<rect x="{x-8}" y="{y-8}" width="82" height="115" rx="7" fill="none" stroke="{color}" stroke-width="2"/>')
            out.extend(board(edges, crowd, x, y, color))
            out.append(f'<text x="{x+33}" y="{y+84}" font-size="14" text-anchor="middle">{cmd}</text>')
            groups = 'group' if len(crowd) == 1 else 'groups'
            out.append(f'<text x="{x+33}" y="{y+100}" font-size="12" text-anchor="middle" fill="{color}">{len(crowd)} {groups}</text>')
    out.extend([
        '<text x="29" y="437" font-size="15">After the first North, another North leaves four groups; West leaves five but gathers them sooner.</text>',
        f'<text x="29" y="462" font-size="15">Best-case greedy across {sum(census.values())} mazes: {census[0]} tie · {census[1]} take one extra command · {census[2]} take two.</text>',
        '</g>', '</svg>'])
    return '\n'.join(out) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stats', action='store_true', help='print the greedy penalty census')
    args = parser.parse_args()
    census, featured = study()
    if args.stats:
        for gap in sorted(key for key in census if key is not None):
            print(f'+{gap} commands: {census[gap]} mazes')
        print(f'No greedy rally: {census[None]} mazes')
        print(f'Featured shortest: {featured[1]}; best greedy: {featured[2]}')
    else:
        print(plate(census, featured), end='')


if __name__ == '__main__':
    main()
