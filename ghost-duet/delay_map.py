#!/usr/bin/env python3
"""Draw Ghost Duet's delay sweep to stdout as a standalone SVG."""
import math
import sys

from make_duet import BEAT, MELODY, RATE, samples

DELAYS = range(0, 145, 2)
PITCHES = 'C C♯ D D♯ E F F♯ G G♯ A A♯ B'.split()
BANDS = ('#202b48', '#345283', '#367b9c', '#43aaa7', '#94d5a0', '#f6db84')


def measure():
    ghost = [value for _, value in samples()]
    padded = [0] * DELAYS[-1] + ghost
    rows = []
    for beat, pitch in enumerate(MELODY):
        if pitch is None:
            continue
        start = beat * BEAT
        note = ghost[start:start + BEAT]
        energy = sum(x * x for x in note)
        ratios = []
        for delay in DELAYS:
            offset = DELAYS[-1] + start - delay
            difference = sum((a - b) ** 2 for a, b in zip(note, padded[offset:offset + BEAT]))
            ratios.append(math.sqrt(difference / energy) / 2)
        rows.append((beat, pitch, ratios))
    return rows


def svg(rows):
    left, top, cell, step = 120, 128, 10, 29
    ref = DELAYS.index(RATE // 1000)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="990" height="525" viewBox="0 0 990 525" role="img" aria-labelledby="title description">',
           '<title id="title">Ghost Duet / A map of what comes back</title>',
           '<desc id="description">Heat map of melody residual after mono fold-down. Each row is a note in score order. The horizontal axis is the delay of the inverted right melody. Dark means near cancellation; bright means strong return.</desc>',
           '<rect width="990" height="525" fill="#111827"/>',
           '<g font-family="monospace" fill="#e2e8f0">',
           '<text x="35" y="57" font-size="29">Ghost Duet / A map of what comes back</text>',
           '<text x="36" y="83" font-size="14" fill="#a7b7cf">Right melody delayed before mono fold-down · ticks excluded</text>',
           '<text x="868" y="117" font-size="12">at 1 ms</text>']
    for ms in range(7):
        x = left + DELAYS.index(ms * RATE // 1000) * cell + cell / 2
        out.append(f'<text x="{x:g}" y="117" font-size="12" text-anchor="middle">{ms} ms</text>')
    for row, (beat, pitch, ratios) in enumerate(rows):
        y = top + row * step
        name = f'{PITCHES[pitch % 12]}{pitch // 12 - 1}'
        out.append(f'<text x="36" y="{y + 17}" font-size="14">{beat + 1:02} / {name}</text>')
        for col, (delay, ratio) in enumerate(zip(DELAYS, ratios)):
            band = min(int(ratio * len(BANDS)), len(BANDS) - 1)
            out.append(f'<rect x="{left + col * cell}" y="{y}" width="{cell}" height="23" fill="{BANDS[band]}" data-ratio="{ratio:.8f}"><title>Beat {beat + 1:02}, {name} · {delay} samples ({1000 * delay / RATE:.3f} ms) · {ratio:.2%} RMS</title></rect>')
        out.append(f'<text x="868" y="{y + 17}" font-size="14">{ratios[ref]:.1%}</text>')
    x = left + ref * cell
    out.append(f'<rect x="{x}" y="{top - 3}" width="{cell}" height="{(len(rows) - 1) * step + 29}" fill="none" stroke="#fff" stroke-width="1.5" pointer-events="none"/>')
    out.append('<text x="36" y="461" font-size="12">RMS left in mono / original left melody</text>')
    for band, color in enumerate(BANDS):
        out.append(f'<rect x="{365 + 35 * band}" y="449" width="35" height="14" fill="{color}"/>')
    out.extend(('<text x="365" y="480" font-size="12">0%</text>',
                '<text x="575" y="480" font-size="12" text-anchor="end">100%</text>',
                '<text x="36" y="504" font-size="12" fill="#a7b7cf">Hover for exact cell values. Ratios are measured before PCM rounding, not loudness.</text>',
                '</g></svg>'))
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.stdout.write(svg(measure()))
