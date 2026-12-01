#!/usr/bin/env python3
"""Draw two pixel shapes whose line counts agree in four directions."""
from collections import Counter

AXIS = range(-1, 5)
DIRECTIONS = (
    ("Rows", (1, 0), (0, 1)),
    ("Columns", (0, 1), (1, 0)),
    ("Down-right", (1, 1), (1, -1)),
    ("Up-right", (1, -1), (1, 1)),
)
COMMON = frozenset({(-1, 1), (1, 1), (1, 2), (2, 1), (2, 2)})


def switch():
    # Subtract a translated copy in each viewing direction. Along that
    # direction the translation stays on the same line, so its counts cancel.
    signed = Counter({(0, 1): 1})
    for _, (dx, dy), _ in DIRECTIONS:
        shifted = {(x + dx, y + dy): weight for (x, y), weight in signed.items()}
        signed.subtract(shifted)
    if any(abs(weight) > 1 for weight in signed.values()):
        raise ValueError("switch is not binary")
    return (frozenset(p for p in signed if signed[p] == 1),
            frozenset(p for p in signed if signed[p] == -1))


def profile(pixels, normal):
    nx, ny = normal
    bins = {nx*x + ny*y for x in AXIS for y in AXIS}
    counts = Counter(nx*x + ny*y for x, y in pixels)
    return tuple(counts[i] for i in sorted(bins))


def plate():
    a, b = switch()
    ink, shared, teal, coral = '#f6efdb', '#9d9baa', '#5de0c2', '#ff987c'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="768" height="486" viewBox="0 0 768 486" role="img" aria-labelledby="title desc">',
           '<title id="title">Four Shadows</title>',
           '<desc id="desc">Two arrangements of nine pixels have the same line counts in four directions. The first is connected through shared edges; the second has an isolated pixel.</desc>',
           '<rect width="768" height="486" rx="18" fill="#171923"/>']

    def text(x, y, value, size=13, fill=ink):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}">{value}</text>')

    svg.append('<g font-family="monospace">')
    text(32, 54, 'FOUR SHADOWS', 34)
    text(34, 79, 'Same counts along every line shown. Different pieces.')
    for label, pixels, color, left, note in (
        ('A', a, teal, 40, 'One piece: 9 pixels'),
        ('B', b, coral, 408, 'Two pieces: 8 + 1 pixels'),
    ):
        text(left, 127, label, 22, color)
        text(left + 34, 125, note)
        svg.append(f'<g id="shape-{label.lower()}">')
        for y in AXIS:
            for x in AXIS:
                px, py = left + (x + 1)*26, 142 + (y + 1)*26
                occupied = (x, y) in pixels | COMMON
                fill = shared if (x, y) in COMMON else color if occupied else '#232634'
                # Adjacent occupied cells visibly touch; lines on empty cells sit outside them.
                svg.append(f'<rect data-cell="{x},{y}" data-hit="{int(occupied)}" x="{px}" y="{py}" width="26" height="26" fill="{fill}"/>')
                if not occupied:
                    svg.append(f'<rect x="{px+0.5}" y="{py+0.5}" width="25" height="25" fill="none" stroke="#373a4b"/>')
                else:
                    svg.append(f'<circle cx="{px+13}" cy="{py+13}" r="1.5" fill="#323341"/>')
        svg.append('</g>')
        if label == 'B':
            svg.append('<path d="M421 218 V312 H438" fill="none" stroke="#f6efdb"/>')
            text(445, 317, 'isolated pixel')
    svg.append(f'<rect x="40" y="315" width="11" height="11" fill="{shared}"/>')
    text(58, 325, 'Shared pixels')
    text(40, 363, 'PIXELS PER LINE  /  SAME FOR A AND B', 15)
    for col, (name, _, normal) in enumerate(DIRECTIONS):
        left = 40 + col*179
        text(left, 391, name)
        svg.append(f'<g id="counts-{col}">')
        for i, count in enumerate(profile(a | COMMON, normal)):
            x = left + 14*i
            height = 6*count
            if height:
                svg.append(f'<rect x="{x}" y="{437-height}" width="8" height="{height}" fill="{teal}"/>')
            svg.append(f'<text x="{x}" y="455" font-size="11" fill="{ink}">{count}</text>')
        svg.append('</g>')
    svg.extend(['</g>', '</svg>'])
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(plate(), end='')
