#!/usr/bin/env python3
"""Draw the backward-moving jam started by one extra car. SVG to stdout."""

from etch import BLOCKED, EMPTY, MOVING, SIZE, step

ROWS = 36
X, Y, DX, DY = 68, 153, 20, 13
INK = '#f0f3f9'
MUTED = '#bbc6d6'


def history():
    road = set(range(0, SIZE, 2)) | {15}
    tagged = 12
    for _ in range(ROWS):
        following, moving = step(road)
        yield road, moving, tagged
        if tagged in moving:
            tagged = (tagged + 1) % SIZE
        road = following


def render():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="776" height="724" viewBox="0 0 776 724" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: One Extra Car</title>',
           '<desc id="desc">Seventeen cars and 32 spaces. Cars move right or wait; the pair of blocked spaces moves left one space per tick. A white outline follows one car through the jam.</desc>',
           '<rect width="776" height="724" fill="#101824"/>',
           f'<g fill="{INK}" font-family="monospace">',
           '<text x="38" y="54" font-size="34" font-weight="bold">ONE EXTRA CAR</text>',
           f'<text x="40" y="83" font-size="14" fill="{MUTED}">17 cars / 32 spaces / all cars decide at the same time</text>',
           f'<text x="{X}" y="114" font-size="13" fill="{BLOCKED}">← THE JAM</text>',
           f'<text x="{X+SIZE*DX-2}" y="114" text-anchor="end" font-size="13" fill="{MOVING}">THE CARS →</text>']
    for i in (0, 4, 8, 12, 16, 20, 24, 28, 31):
        svg.append(f'<text x="{X+DX*i+9}" y="141" text-anchor="middle" font-size="11" fill="{MUTED}">{i:02}</text>')
    for t, (road, moving, tagged) in enumerate(history()):
        y = Y + t*DY
        svg.append(f'<g data-tick="{t}" data-moves="{len(moving)}">')
        if t % 5 == 0:
            svg.append(f'<text x="{X-10}" y="{y+9}" text-anchor="end" font-size="11" fill="{MUTED}">t{t:02}</text>')
        for i in range(SIZE):
            color = MOVING if i in moving else BLOCKED if i in road else EMPTY
            x = X + DX*i
            svg.append(f'<rect data-space="{i}" x="{x}" y="{y}" width="18" height="11" rx="2" fill="{color}">'
                       f'<title>Tick {t}, space {i}: {"moves" if i in moving else "blocked" if i in road else "empty"}{" (tagged car)" if i == tagged else ""}</title></rect>')
            if i == tagged:
                svg.append(f'<rect data-tagged="{i}" x="{x+1}" y="{y+1}" width="16" height="9" rx="1" fill="none" stroke="{INK}" stroke-width="2" pointer-events="none"/>')
        svg.append('</g>')
    for x, color, label in [(68, MOVING, 'Moves'), (184, BLOCKED, 'Blocked'), (318, EMPTY, 'Empty'), (434, INK, 'Follow this car')]:
        style = f'fill="{color}"' if color != INK else f'fill="none" stroke="{INK}" stroke-width="2"'
        svg.append(f'<rect x="{x}" y="642" width="16" height="11" rx="2" {style}/>'
                   f'<text x="{x+25}" y="652" font-size="13">{label}</text>')
    svg.append(f'<text x="68" y="684" fill="{MUTED}" font-size="13">Time runs down. Space 31 touches space 00 on the ring.</text>')
    svg.append('</g></svg>')
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(render(), end='')
