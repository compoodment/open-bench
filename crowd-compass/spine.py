"""Draw three corridor mazes and count which fixed greedy priorities gather them."""

import argparse
from collections import Counter
from itertools import product

from grid_study import PRIORITIES, controls, fixed_priority, moving_graph, search

WIDTH = 6
STRAIGHT = (1,) * (WIDTH - 1)
KINK = STRAIGHT[:-1] + (0,)


def corridors(height, profile):
    """All vertical passages, one horizontal passage per neighboring column pair."""
    width = len(profile) + 1
    return tuple((i, i + width) for i in range(width * (height - 1))) + tuple(
        (row * width + col, row * width + col + 1)
        for col, row in enumerate(profile)
    )


def outcomes(height, profile):
    width = len(profile) + 1
    start = frozenset(range(width * height))
    moves = controls(width, height, corridors(height, profile))
    _, reached = search(moves, greedy=True, exhaust=True)
    graph = moving_graph(moves, reached)
    return {p: fixed_priority(graph, start, p) for p in PRIORITIES}


def winners(results):
    return sum(not cycle for _, cycle in results.values())


def census(height, width):
    return Counter(winners(outcomes(height, p))
                   for p in product(range(height), repeat=width - 1))


def plate():
    counts = census(3, WIDTH)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="936" height="548" viewBox="0 0 936 548" role="img" aria-labelledby="title desc">',
           '<title id="title">One Row Too Far</title>',
           '<desc id="desc">A straight corridor on the middle row works under all 24 fixed greedy priorities. Add a bottom row and 12 cycle; move the last doorway up instead and 20 cycle.</desc>',
           '<rect width="936" height="548" fill="#161c24"/>',
           '<g font-family="sans-serif" fill="#f4eddc">',
           '<text x="28" y="51" font-size="36" font-weight="bold">One Row Too Far</text>',
           '<text x="30" y="81" font-size="16">One doorway between each pair of columns. All vertical passages open.</text>']
    examples = ((3, STRAIGHT, '01 / MIDDLE SPINE', 'NNS → EEEEE gathers', 'Row 2 catches either approach.'),
                (4, STRAIGHT, '02 / ONE MORE ROW', 'SSS → (NS) forever', 'Rows 4 and 3 never touch row 2.'),
                (3, KINK, '03 / ONE KINK', 'NNE → (WE) forever', 'The crowd bounces on the top row.'))
    for i, (height, profile, label, route, detail) in enumerate(examples):
        x = 28 + i * 298
        score = winners(outcomes(height, profile))
        ink = '#9ddbc6' if score == 24 else '#f7be83'
        out.extend([f'<rect x="{x}" y="105" width="284" height="261" rx="8" fill="#232c36"/>',
                    f'<text x="{x+16}" y="132" font-size="13" font-weight="bold">{label}</text>'])
        for a, b in corridors(height, profile):
            x1, y1 = x + 36 + 42*(a % WIDTH), 160 + 30*(a // WIDTH)
            x2, y2 = x + 36 + 42*(b % WIDTH), 160 + 30*(b // WIDTH)
            color = '#717e8d' if b - a == WIDTH else ink
            out.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="4"/>')
        for j in range(height * WIDTH):
            out.append(f'<circle cx="{x+36+42*(j % WIDTH)}" cy="{160+30*(j // WIDTH)}" r="4" fill="#f4eddc"/>')
        out.extend([f'<text x="{x+16}" y="290" fill="{ink}" font-size="26" font-weight="bold">{score}/24 gather</text>',
                    f'<text x="{x+16}" y="320" font-family="monospace" font-size="16">{route}</text>',
                    f'<text x="{x+16}" y="344" font-size="14">{detail}</text>'])
    out.extend([f'<text x="30" y="403" font-size="17" font-weight="bold">ALL {sum(counts.values())} DOORWAY PROFILES ON A 3 × {WIDTH} BOARD</text>',
                '<text x="30" y="429" font-size="14">Winning priorities →</text>',
                '<text x="30" y="466" font-size="14">Number of profiles →</text>'])
    for i, (score, n) in enumerate(sorted(counts.items())):
        x = 230 + i * 96
        color = '#9ddbc6' if score == 24 else '#b2bdca'
        out.extend([f'<text x="{x}" y="429" text-anchor="middle" font-size="15" fill="{color}">{score}</text>',
                    f'<text x="{x}" y="466" text-anchor="middle" font-size="24" font-weight="bold">{n}</text>'])
    out.extend(['<path d="M30 488H906" stroke="#556473"/>',
                '<text x="30" y="519" font-size="14">Greedy: among commands that change the occupied cells, choose one leaving the fewest groups.</text>',
                '</g>', '</svg>'])
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stats', action='store_true', help='print the 3 × 6 census instead of the SVG')
    if parser.parse_args().stats:
        print('winning priorities : number of profiles')
        for score, count in sorted(census(3, WIDTH).items()):
            print(f'{score:18} : {count}')
    else:
        print(plate(), end='')
