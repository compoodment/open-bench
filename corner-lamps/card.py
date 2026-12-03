"""Draw a print puzzle about toggling the corners of squares."""

import argparse
from html import escape
from itertools import combinations

N = 5
START = ('...##', '...##', '.#..#', '#..#.', '##.##')
TIED = ('.#..#', '###.#', '.##..', '.##..', '#.#..')
FORK = ('####.', '###.#', '..#.#', '..##.', '.....')
SIDESTEP = ('..#.#', '#...#', '.####', '#...#', '.#.#.')
CARDS = {1: ('Corner Lamps', START), 2: ('Two Bright Traps', TIED),
         3: ('The Bright Fork', FORK), 4: ('The Sidestep', SIDESTEP)}
Square = tuple[int, int, int]  # upper left column, upper left row, side length


def bits(rows):
    return sum(1 << (x + N*y) for y, row in enumerate(rows)
               for x, ch in enumerate(row) if ch == '#')


def corners(square):
    x, y, d = square
    return ((x, y), (x+d, y), (x, y+d), (x+d, y+d))


def flip(square):
    return sum(1 << (x + N*y) for x, y in corners(square))


SQUARES = tuple((x, y, d) for d in range(1, N)
                for y in range(N-d) for x in range(N-d))


def solutions(state, length, first=None):
    """Find distinct sets of moves; order does not matter. Optionally require one."""
    pool = tuple((s, flip(s)) for s in SQUARES if s != first)
    prefix = () if first is None else (first,)
    if prefix:
        state ^= flip(first)
    for moves in combinations(pool, length - len(prefix)):
        remaining = state
        for _, mask in moves:
            remaining ^= mask
        if remaining == 0:
            yield prefix + tuple(s for s, _ in moves)


def text(x, y, value, cls='body'):
    return f'<text x="{x}" y="{y}" class="{cls}">{escape(value)}</text>'


def board(x0, y0, step, state=0, square=None):
    elements = []
    end = (N-1)*step
    for i, col in enumerate('ABCDE'):
        p = i*step
        elements += [
            text(x0+p, y0-19, col, 'coord col'), text(x0-20, y0+p+4, str(i+1), 'coord'),
            f'<path class="grid" d="M{x0+p} {y0}v{end} M{x0} {y0+p}h{end}"/>',
        ]
    if square is not None:
        x, y, d = square
        elements.append(f'<rect class="outline" x="{x0+x*step}" y="{y0+y*step}" '
                        f'width="{d*step}" height="{d*step}"/>')
    for y in range(N):
        for x in range(N):
            lit = state & (1 << (x + N*y))
            elements.append(f'<circle class="{"on" if lit else "off"}" '
                            f'cx="{x0+x*step}" cy="{y0+y*step}" r="{7 if step >= 30 else 5}"/>')
    return elements


def span(square):
    (x, y), *_, (u, v) = corners(square)
    return f'{"ABCDE"[x]}{y+1} to {"ABCDE"[u]}{v+1}'


def draw(answer=False, number=1):
    label = 'Answer key' if answer else 'Puzzle card'
    name, rows = CARDS[number]
    desc = ('The four moves that turn all the lamps off, with the grid after each move.' if answer
            else 'Switch off the twelve filled lamps in four moves. The starting rows are: '
                 + ', '.join(rows) + '. Four blank grids are provided for working.')
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="8.5in" height="11in" '
        'viewBox="0 0 816 1056" role="img" aria-labelledby="title desc">',
        f'<title id="title">{name} — {label}</title>', f'<desc id="desc">{desc}</desc>',
        '''<style>
        text { font-family: sans-serif; fill: #182b36; }
        .hero { font-family: serif; font-size: 64px; }
        .body { font-size: 19px; }
        .tag { font-size: 15px; font-weight: bold; letter-spacing: 2px; }
        .coord { font-size: 12px; text-anchor: end; }
        .col { text-anchor: middle; }
        .grid { fill: none; stroke: #b6c1c6; }
        .outline { fill: none; stroke: #8c4a24; stroke-width: 3; }
        .off { fill: white; stroke: #182b36; stroke-width: 1.4; }
        .on { fill: #182b36; stroke: #182b36; stroke-width: 1.4; }
        .rule { stroke: #182b36; }
        </style>''',
        '<rect width="816" height="1056" fill="white"/>',
        text(56, 70, f'OPEN BENCH / {label.upper()}', 'tag'),
        text(54, 140, name, 'hero'),
        '<path class="rule" d="M56 163H760 M56 986H760"/>',
    ]
    start = bits(rows)
    if answer:
        (route,) = solutions(start, 4)
        baits = tuple(s for s in SQUARES if start & flip(s) == flip(s))
        out += [text(56, 207, 'These are the only four squares that work together.'),
                text(56, 238, 'Play them in any order. The grids show the lamps after each move.')]
        state = start
        counts = [state.bit_count()]
        for i, square in enumerate(route):
            x, y = 94 + (i % 2)*370, 353 + (i // 2)*279
            state ^= flip(square)
            counts.append(state.bit_count())
            out += [text(x-38, y-62, f'{i+1} / {span(square)}', 'tag'),
                    *board(x, y, 44, state, square)]
        if number == 4:
            out += [text(56, 895, 'SAME COUNT, DIFFERENT BOARD', 'tag'),
                    text(56, 923, 'Lamps lit: ' + ' → '.join(map(str, counts)) + '.'),
                    text(56, 947, 'Move 2 turns two lamps off and two on.'),
                    text(56, 971, 'If every move must lower the count, you always get stuck at four.')]
        elif number == 3:
            good = next(s for s in baits if s in route)
            bad = next(s for s in baits if s not in route)
            out += [text(56, 895, 'THE BRIGHT FORK', 'tag'),
                    text(56, 923, 'Both openings clear four lamps; the best next move clears two net.'),
                    text(56, 947, f'Open with {span(good)} and you can finish in four moves.'),
                    text(56, 971, f'Open with {span(bad)} and you need five moves total.')]
        elif number == 2:
            a, b = baits
            out += [text(56, 895, 'SAME FIRST GAIN, DIFFERENT COST', 'tag'),
                    text(56, 928, 'Both squares turn off four lamps, but neither fits the solution.'),
                    text(56, 955, f'{span(a)} needs five moves total; {span(b)} needs six.')]
        else:
            (bait,) = baits
            out += [text(56, 895, 'THE TEMPTING SQUARE', 'tag'),
                    text(56, 928, f'{span(bait)} turns off four lamps at once. But if you start there,'),
                    text(56, 955, 'you need at least five moves total, not four.')]
    else:
        out += [text(56, 209, 'Turn off all twelve filled lamps in four moves.'),
                text(56, 270, 'START', 'tag'), *board(85, 314, 46, start),
                text(354, 270, 'ONE MOVE', 'tag'),
                text(354, 315, 'Choose a square of any size.'),
                text(354, 344, 'Its sides must follow the grid.'),
                text(354, 387, 'Flip the four corners only:'),
                text(354, 416, 'filled becomes empty, empty becomes filled.'),
                text(354, 459, 'Everything between the corners stays put.')]
        if number == 3:
            out += [text(354, 500, 'Two openings clear four lamps each.'),
                    text(354, 526, 'Can you tell which one to trust?')]
        elif number == 4:
            out += [text(354, 500, 'Does every move need to leave fewer'),
                    text(354, 526, 'lamps lit than the one before?')]
        out += ['<path class="rule" d="M56 549H760"/>',
                text(56, 592, 'SCRATCH SPACE', 'tag'),
                text(56, 625, 'Sketch your chosen squares or keep track of the lamps after each move.')]
        for i in range(4):
            x = 81 + i*179
            out += [text(x-25, 705, f'MOVE {i+1}', 'tag'), *board(x, 771, 30)]
    out += [text(56, 1020, f'CORNER LAMPS / {number:02}', 'tag'), '</svg>']
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--answer', action='store_true', help='draw the spoiler instead of the card')
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--tied', action='store_true', help='draw the Two Bright Traps card')
    choice.add_argument('--fork', action='store_true', help='draw The Bright Fork card')
    choice.add_argument('--sidestep', action='store_true', help='draw The Sidestep card')
    args = parser.parse_args()
    print(draw(args.answer, 4 if args.sidestep else 3 if args.fork else 2 if args.tied else 1), end='')