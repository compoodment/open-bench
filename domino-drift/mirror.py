#!/usr/bin/env python3
"""Draw two shortest routes paired by transpose and time reversal."""
import drift
import triple

N = triple.SIZE


def transpose(cell):
    row, col = divmod(cell, N)
    return col * N + row


def reflected_board(board):
    return frozenset(drift.domino(transpose(a), transpose(b)) for a, b in board)


def mirrored_route(route, boards):
    index = {board: i for i, board in enumerate(boards)}
    return tuple(index[reflected_board(boards[i])] for i in reversed(route))


def middle_route(result):
    """Take a witness through a center flip at the middle step."""
    layers, edges = drift.corridor(result.adj, result.start, result.end)
    middle = set(layers[len(layers) // 2 - 1])
    prev, nxt = {}, {}
    for a, b in edges:
        prev.setdefault(b, a)
        nxt.setdefault(a, b)
    a, b = next((a, b) for a, b in edges
                if a in middle and result.labels[a, b] == triple.CENTER)
    prefix, suffix = [a], [b]
    while prefix[-1] in prev:
        prefix.append(prev[prefix[-1]])
    while suffix[-1] in nxt:
        suffix.append(nxt[suffix[-1]])
    return tuple(prefix[::-1] + suffix)


def draw(result):
    route = middle_route(result)
    other = mirrored_route(route, result.boards)
    steps = len(route) - 1
    half = steps // 2
    count = result.timings[1, half + 1, steps]
    bg, pale, muted = '#161923', '#f4eee3', '#bac4d3'
    gold, cyan, lilac, grid = '#ffc681', '#81decf', '#c4acf4', '#364256'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="514" '
           'viewBox="0 0 1060 514" role="img" aria-labelledby="title desc">',
           '<title id="title">The Route in the Mirror</title>',
           '<desc id="desc">Two shortest domino routes paired by reversing their moves and '
           'reflecting the board across its main diagonal. No route is its own partner.</desc>',
           '<style>text{font-family:monospace}</style>']

    def rect(x, y, w, h, color, rx=0):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="{rx}"/>')

    def text(x, y, msg, size=15, color=pale, anchor='start'):
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'text-anchor="{anchor}">{msg}</text>')

    rect(0, 0, 1060, 514, bg)
    text(32, 54, 'THE ROUTE IN THE MIRROR', 37)
    text(33, 85, 'Read the moves backward. Reflect every square across the main diagonal.', 16, muted)
    text(33, 126, 'ROUTE A', 14, cyan)
    text(33, 236, 'ROUTE B', 14, lilac)
    text(1024, 126, 'Each tile marks the upper-left cell of a 2 × 2 flip.', 14, muted, 'end')
    text(1024, 236, 'Hover a tile for its flip direction and partner step.', 14, muted, 'end')
    for step in (1, 4, 8, 12, 16, 18, 20, 24, 28, 32, 35):
        text(56 + 28 * (step - 1), 200, step, 14, gold if step == 18 else muted, 'middle')
    for row, y, color in ((route, 141, cyan), (other, 251, lilac)):
        for step, (a, b) in enumerate(zip(row, row[1:]), 1):
            square = result.labels[a, b]
            r, c = divmod(square, N)
            x = 43 + 28 * (step - 1)
            u, v = min(result.boards[a] - result.boards[b])
            direction = 'H→V' if v == u + 1 else 'V→H'
            out.append(f'<g class="move" data-step="{step}" data-square="{square}">'
                       f'<title>Step {step}: row {r+1}, column {c+1}, {direction}; '
                       f'partner step {steps+1-step}</title>')
            rect(x, y, 25, 25, grid, 2)
            if square == triple.CENTER:
                rect(x+1, y+1, 23, 23, bg, 2)
            rect(x+2+4*c, y+2+4*r, 5, 5, gold if square == triple.CENTER else color, 1)
            out.append('</g>')
    rect(32, 310, 996, 1, grid)
    # The corner cell lies on the mirror line and outside the central flip.
    # Both middle boards therefore have the same domino covering it.
    for r in range(N):
        for c in range(N):
            rect(33+23*c, 339+23*r, 21, 21, '#263449' if r == c else grid, 2)
    rect(79, 385, 44, 44, '#80664d', 2)
    _, q = next(d for d in result.boards[route[half]] if 0 in d)
    for cell in (q, transpose(q)):
        r, c = divmod(cell, N)
        rect(33+23*c, 339+23*r, 21, 21, cyan if cell == q else lilac, 2)
    rect(33, 339, 21, 21, pale, 2)
    out.append('<path d="M33 339L169 475" stroke="#f4eee3" stroke-width="1" stroke-dasharray="3 4"/>')
    text(200, 358, 'WHY NO ROUTE IS ITS OWN PARTNER', 17, gold)
    text(200, 385, 'A self-paired route would need a center flip at step 18.')
    text(200, 409, 'That flip leaves the corner domino alone, but reflection turns it.')
    text(200, 444, f'{count:,} routes hit the center at step 18.', 16)
    text(200, 469, f'All split into {count//2:,} distinct pairs.', 16, muted)
    return '\n'.join(out + ['</svg>', ''])


if __name__ == '__main__':
    print(draw(triple.study()), end='')
