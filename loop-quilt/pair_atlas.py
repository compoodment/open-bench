#!/usr/bin/env python3
"""Draw where adjacent flips disagree with the sum of their solo effects."""
import argparse
from collections import Counter
from itertools import product

from quilt import COLS, ROWS, TILE, path_data, weave

GRID_X, GRID_Y = 40, 118
STYLES = {-2: ('#a5bcff', 8), -1: ('#a5bcff', 4), 0: ('#4b596a', 2),
          1: ('#ffc66d', 4), 2: ('#ffc66d', 8)}


def study(seed):
    original = weave(COLS, ROWS, seed)
    baseline = sum(closed for closed, _ in original)

    def delta(*tiles):
        return sum(closed for closed, _ in weave(COLS, ROWS, seed, flips=tiles)) - baseline

    solo = {tile: delta(tile) for tile in product(range(ROWS), range(COLS))}
    pairs = [(a, b, solo[a] + solo[b], delta(a, b)) for a in solo
             for b in ((a[0], a[1]+1), (a[0]+1, a[1])) if b in solo]
    return original, solo, pairs


def center(tile):
    row, col = tile
    return col*TILE+TILE//2, row*TILE+TILE//2


def coords(tile):
    return f'({tile[0]+1}, {tile[1]+1})'


def render(seed):
    original, solo, pairs = study(seed)
    counts = Counter(actual - predicted for _, _, predicted, actual in pairs)
    w, h = COLS*TILE, ROWS*TILE
    footer = GRID_Y + h
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w+80}" height="{footer+153}" role="img" aria-labelledby="title desc">',
        '<title id="title">Loop Quilt: Pair Atlas</title>',
        f'<desc id="desc">Seed {seed}. In {len(pairs)-counts[0]} of {len(pairs)} edge-sharing pairs, flipping both changes the loop count by more or less than the sum of the solo changes.</desc>',
        '<rect width="100%" height="100%" fill="#151d26"/>',
        '<text x="40" y="45" fill="#f3e8d1" font-family="serif" font-size="32">Loop Quilt: Pair Atlas</text>',
        '<g font-family="monospace" font-size="13" fill="#c7d1d9">',
        f'<text x="40" y="71">Seed {seed} / {len(pairs)-counts[0]} of {len(pairs)} pairs disagree with the solo sum</text>',
        '<text x="40" y="91">Hover a link to compare the two solo flips with the double flip.</text>',
        f'<g transform="translate({GRID_X} {GRID_Y})">',
        f'<rect width="{w}" height="{h}" rx="4" fill="#1b2631"/>',
    ]
    for _, arcs in original:
        out.append(f'<path d="{path_data(arcs)}" fill="none" stroke="#8293a3" stroke-opacity=".27" stroke-width="1.5"/>')
    for col in range(COLS):
        out.append(f'<text x="{center((0,col))[0]}" y="-6" text-anchor="middle" font-size="11">{col+1}</text>')
    for row in range(ROWS):
        out.append(f'<text x="-12" y="{center((row,0))[1]+4}" text-anchor="middle" font-size="11">{row+1}</text>')
    for a, b, predicted, actual in pairs:
        x1, y1 = center(a)
        x2, y2 = center(b)
        excess = actual - predicted
        color, width = STYLES[excess]
        # Leave space around the tile-center dots so each link has a distinct hit target.
        dx, dy = (x2-x1)//6, (y2-y1)//6
        path = f'M{x1+dx} {y1+dy}L{x2-dx} {y2-dy}'
        out.append(f'<g data-a="{coords(a)}" data-b="{coords(b)}" data-predicted="{predicted}" data-actual="{actual}">'
                   f'<title>{coords(a)} and {coords(b)} (row, column): solo {solo[a]:+d} and {solo[b]:+d}; '
                   f'expected {predicted:+d}, actual {actual:+d} closed loops.</title>'
                   f'<path d="{path}" stroke="transparent" stroke-width="14"/>'
                   f'<path d="{path}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/></g>')
    for tile in solo:
        x, y = center(tile)
        out.append(f'<circle cx="{x}" cy="{y}" r="2.5" fill="#8d9daf"/>')
    out.extend(['</g>', f'<text x="40" y="{footer+28}">Actual loop change minus the sum of the solo changes</text>'])
    for i, (excess, (color, width)) in enumerate(STYLES.items()):
        x, y = 45 + i*116, footer+52
        label = '0' if excess == 0 else f'{excess:+d}'
        out.append(f'<path d="M{x} {y}h20" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
                   f'<text x="{x+31}" y="{y+5}">{label}: {counts[excess]}</text>')
    example = next(((a, b) for a, b, predicted, actual in pairs if predicted == -2 and actual == 0), None)
    if example:
        a, b = example
        out.append(f'<text x="40" y="{footer+86}" fill="#ffc66d">Try {coords(a)} and {coords(b)} (row, column): each alone removes a loop;</text>'
                   f'<text x="40" y="{footer+106}" fill="#ffc66d">together they leave the loop count unchanged.</text>')
    out.append(f'<text x="40" y="{footer+131}" font-size="12">Counts closed loops only, not the pairing of threads at the border.</text>')
    return '\n'.join(out + ['</g>', '</svg>'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed', nargs='?', type=int, default=97)
    print(render(parser.parse_args().seed))


if __name__ == '__main__':
    main()
