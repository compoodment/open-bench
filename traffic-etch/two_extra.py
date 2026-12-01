#!/usr/bin/env python3
"""Compare two spacings for extra cars on an alternating ring. SVG to stdout."""

from etch import BLOCKED, EMPTY, MOVING, SIZE, step

INK, MUTED = '#f0f3f9', '#bbc6d6'
Y, DX, DY = 167, 12, 12
PANELS = (
    ('apart', 53, '01 / TWO JAMS', (15, 25), 'Two pairs stay the same distance apart.'),
    ('together', 503, '02 / ONE WIDE JAM', (13, 15), 'Four blocked cars, already together at t00.'),
)


def render():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="928" height="686" viewBox="0 0 928 686" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: Two Extra Cars</title>',
           '<desc id="desc">Two runs on a 32-space ring. Fill two gaps in an alternating start. In one run two small jams stay apart; in the other one wide jam is present from the start. In both, blocked positions drift left together while individual cars move right or wait.</desc>',
           '<rect width="928" height="686" fill="#101824"/>',
           f'<g fill="{INK}" font-family="monospace">',
           '<text x="38" y="53" font-size="34" font-weight="bold">TWO EXTRA CARS</text>',
           f'<text x="40" y="82" font-size="14" fill="{MUTED}">Fill two gaps in an alternating ring. Do the jams catch each other?</text>']
    for key, x, heading, extras, caption in PANELS:
        svg.append(f'<g id="{key}"><text x="{x}" y="122" font-size="17">{heading}</text>')
        svg.append(f'<text x="{x+DX*SIZE-2}" y="122" text-anchor="end" font-size="12" fill="{MUTED}">added at {extras[0]} + {extras[1]}</text>')
        for i in (0, 8, 16, 24, 31):
            svg.append(f'<text x="{x+DX*i+5}" y="155" text-anchor="middle" font-size="10" fill="{MUTED}">{i:02}</text>')
        road = set(range(0, SIZE, 2)) | set(extras)
        for t in range(SIZE):
            following, moving = step(road)
            y = Y + t*DY
            svg.append(f'<g data-tick="{t}">')
            if t % 5 == 0:
                svg.append(f'<text x="{x-7}" y="{y+8}" text-anchor="end" font-size="10" fill="{MUTED}">t{t:02}</text>')
            for i in range(SIZE):
                state, color = ('moves', MOVING) if i in moving else ('blocked', BLOCKED) if i in road else ('empty', EMPTY)
                svg.append(f'<rect data-space="{i}" x="{x+DX*i}" y="{y}" width="10" height="10" rx="1" fill="{color}">'
                           f'<title>Tick {t}, space {i}: {state}</title></rect>')
            svg.append('</g>')
            road = following
        svg.append(f'<text x="{x}" y="575" font-size="13">{caption}</text></g>')
    for x, color, label in [(53, MOVING, 'Moves'), (168, BLOCKED, 'Blocked'), (300, EMPTY, 'Empty')]:
        svg.append(f'<rect x="{x}" y="600" width="12" height="12" rx="1" fill="{color}"/>'
                   f'<text x="{x+20}" y="610" font-size="13">{label}</text>')
    svg.append(f'<text x="53" y="641" font-size="13" fill="{MUTED}">Time runs down; 31 wraps to 00. Every empty space shifts left one slot per tick.</text>')
    svg.append(f'<text x="53" y="662" font-size="13" fill="{MUTED}">No two empty spaces touch, so each is filled by the car immediately to its left.</text>')
    svg.append('</g></svg>')
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(render(), end='')
