#!/usr/bin/env python3
"""Draw two histories of the same toy ring road. SVG goes to stdout."""

SIZE, ROWS = 32, 22
EMPTY, BLOCKED, MOVING = '#212d3e', '#f7a868', '#6ee7d6'


def step(road):
    """Return the next road and departure indices; all cars decide at once."""
    departures = {i for i in road if (i + 1) % SIZE not in road}
    return (road - departures) | {(i + 1) % SIZE for i in departures}, departures


def render():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="560" viewBox="0 0 960 560" role="img" aria-labelledby="title desc">',
           '<title id="title">Traffic Etch: same road, different jam</title>',
           '<desc id="desc">Sixteen cars on a 32-space ring. The alternating start moves freely from tick zero. The packed start releases one additional car each tick until all move at tick 15.</desc>',
           '<rect width="960" height="560" fill="#101824"/>',
           '<g fill="#f0f3f9" font-family="monospace">',
           '<text x="50" y="60" font-size="36" font-weight="bold">TRAFFIC ETCH</text>',
           '<text x="52" y="91" font-size="15" fill="#bbc6d6">16 cars. 32 spaces. Move right if the next space is empty. Decide together.</text>']
    for key, x, title, start in [('spaced', 82, '01 / ALTERNATING START', range(0, SIZE, 2)),
                                  ('packed', 542, '02 / PACKED START', range(8, 24))]:
        svg.append(f'<g id="{key}"><text x="{x}" y="143" font-size="17">{title}</text>')
        svg.append(f'<text x="{x+360}" y="143" font-size="11" fill="#bbc6d6">MOVE</text>')
        road = set(start)
        for t in range(ROWS):
            following, moving = step(road)
            y = 161 + 14*t
            if t % 5 == 0:
                svg.append(f'<text x="{x-10}" y="{y+10}" text-anchor="end" font-size="11" fill="#bbc6d6">t{t:02}</text>')
            if t == 15:
                svg.append(f'<rect x="{x-3}" y="{y-2}" width="399" height="16" rx="3" fill="none" stroke="#71839a"/>')
            svg.append(f'<g data-tick="{t}" data-moves="{len(moving)}">')
            for i in range(SIZE):
                color = MOVING if i in moving else BLOCKED if i in road else EMPTY
                svg.append(f'<rect data-space="{i}" x="{x+11*i}" y="{y}" width="10" height="12" rx="2" fill="{color}"/>')
            svg.append(f'<text x="{x+375}" y="{y+10}" text-anchor="middle" font-size="11" fill="{MOVING if len(moving)==16 else BLOCKED}">{len(moving):02}</text></g>')
            road = following
        svg.append('</g>')
    for x, color, label in [(52, MOVING, 'Moves this tick'), (248, BLOCKED, 'Blocked this tick'), (462, EMPTY, 'Empty space')]:
        svg.append(f'<rect x="{x}" y="493" width="13" height="13" rx="2" fill="{color}"/>')
        svg.append(f'<text x="{x+22}" y="504" font-size="13">{label}</text>')
    svg.append('<text x="52" y="535" font-size="13" fill="#bbc6d6">Time runs down. Each road wraps from its right edge to its left edge.</text></g></svg>')
    return '\n'.join(svg) + '\n'


if __name__ == '__main__':
    print(render(), end='')
