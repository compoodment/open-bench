#!/usr/bin/env python3
"""Draw one traffic history in two frames. SVG to stdout; standard library only."""

from etch import BLOCKED, EMPTY, MOVING, SIZE, step

START = '10100101010101011011111010101010'
ROWS, ABSORPTION = 12, 6
DX, DY, Y = 13, 19, 160
INK, MUTED, GAP = '#f0f3f9', '#bbc6d6', '#9eb6ff'


def history():
    road = {i for i, bit in enumerate(START) if bit == '1'}
    for _ in range(ROWS):
        following, moving = step(road)
        yield road, moving
        road = following


def render():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="515" viewBox="0 0 1000 515" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: The Jam Eraser</title>',
           '<desc id="desc">The same ring road in two frames. The left panel shows fixed road positions; the right follows the jams left one slot per tick. The marked pair of neighboring empty spaces reaches the small jam and erases it at tick six. The larger jam stays intact.</desc>',
           '<rect width="1000" height="515" fill="#101824"/>',
           f'<g fill="{INK}" font-family="monospace">',
           '<text x="45" y="54" font-size="34" font-weight="bold">THE JAM ERASER</text>',
           f'<text x="47" y="83" font-size="14" fill="{MUTED}">18 cars, 32 spaces, two jams. One vanishes. Did they merge?</text>']
    for key, x, heading, caption in (
        ('road', 52, '01 / FIXED ROAD', 'Both jams drift left until the small one vanishes.'),
        ('drift', 532, '02 / FOLLOW THE JAMS', 'The double gap runs into the small jam, not the big one.'),
    ):
        svg.append(f'<g id="{key}"><text x="{x}" y="122" font-size="17">{heading}</text>')
        for col in (0, 8, 16, 24, 31):
            svg.append(f'<text x="{x+DX*col+5}" y="149" text-anchor="middle" font-size="10" fill="{MUTED}">{col:02}</text>')
        for t, (road, moving) in enumerate(history()):
            y = Y + DY*t
            if t == ABSORPTION:
                svg.append(f'<rect x="{x-3}" y="{y-3}" width="419" height="18" rx="4" fill="none" stroke="#71839a"/>')
            if t in (0, 3, ABSORPTION, 9, ROWS-1):
                svg.append(f'<text x="{x-8}" y="{y+9}" text-anchor="end" font-size="10" fill="{MUTED}">t{t:02}</text>')
            svg.append(f'<g data-tick="{t}">')
            for col in range(SIZE):
                i = (col - t) % SIZE if key == 'drift' else col
                state, color = ('moves', MOVING) if i in moving else ('blocked', BLOCKED) if i in road else ('empty', EMPTY)
                px = x + DX*col
                svg.append(f'<rect data-space="{i}" x="{px}" y="{y}" width="11" height="12" rx="1" fill="{color}">'
                           f'<title>Tick {t}, road space {i}: {state}</title></rect>')
                if i not in road and ((i-1) % SIZE not in road or (i+1) % SIZE not in road):
                    svg.append(f'<circle data-gap="{i}" cx="{px+5.5}" cy="{y+6}" r="2.4" fill="{GAP}"/>')
            svg.append('</g>')
        svg.append(f'<text x="{x}" y="407" font-size="12">{caption}</text></g>')
    for x, color, label in ((52, MOVING, 'Moves'), (162, BLOCKED, 'Blocked'), (284, EMPTY, 'Empty'), (402, GAP, 'Neighboring empties')):
        mark = (f'<circle cx="{x+6}" cy="{436}" r="2.4" fill="{color}"/>' if color == GAP else
                f'<rect x="{x}" y="430" width="12" height="12" rx="1" fill="{color}"/>')
        svg.append(f'{mark}<text x="{x+20}" y="440" font-size="13">{label}</text>')
    svg.append(f'<text x="52" y="474" font-size="13" fill="{MUTED}">Time runs down. The right view shifts its origin left one slot per tick; both views wrap.</text>')
    svg.append(f'<text x="52" y="495" font-size="13" fill="{MUTED}">A blocked slot can only shift left or disappear. The stripes cannot grow together.</text>')
    svg.append('</g></svg>')
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(render(), end='')
