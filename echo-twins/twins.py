#!/usr/bin/env python3
"""Draw two cyclic rhythms, or render them together or solo as mono WAVs."""

import argparse
import io
import math
import struct
import sys
import wave

SLOTS = 12
PATTERNS = ((0, 1, 3, 7), (0, 1, 4, 6))
RATE = 24000
STEP = 2880
REPEATS = 3


def lags(pattern):
    return [sum((hit + d) % SLOTS in pattern for hit in pattern)
            for d in range(SLOTS)]


def gaps(pattern):
    return [(b - a) % SLOTS for a, b in zip(pattern, pattern[1:] + pattern[:1])]


def audio(solo=None):
    # The same short, decaying knock at every onset; no downbeat accent.
    pulse = [round(14500 * math.sin(2 * math.pi * 440 * i / RATE)
                   * (1 - i / 720) ** 3) for i in range(720)]
    silence = [0] * STEP
    frames = []
    patterns = PATTERNS if solo is None else (PATTERNS['AB'.index(solo)],)
    repeats = REPEATS if solo is None else 2
    for i, pattern in enumerate(patterns):
        if i:
            frames.extend(silence * 4)
        for _ in range(repeats):
            for slot in range(SLOTS):
                frames.extend(pulse + silence[len(pulse):] if slot in pattern else silence)
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as out:
        out.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        out.writeframes(struct.pack(f'<{len(frames)}h', *frames))
    return buf.getvalue()


def plate():
    ink, muted = '#f7ecda', '#9cabc0'
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="500" viewBox="0 0 720 500" role="img" aria-labelledby="title desc">',
             '<title id="title">Echo Twins</title>',
             '<desc id="desc">Two different twelve-slot rhythms have the same number of overlapping hits at every circular delay.</desc>',
             '<rect width="720" height="500" rx="18" fill="#141c2b"/>']

    def text(x, y, value, size=14, color=ink, anchor='start'):
        parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="monospace" text-anchor="{anchor}">{value}</text>')

    text(32, 54, 'ECHO TWINS', 34)
    text(32, 80, 'Different rhythms, identical circular echo counts.', 15, muted)
    for name, center, color, pattern in zip('AB', (185, 535), ('#f4af65', '#73d9cf'), PATTERNS):
        parts.append(f'<circle cx="{center}" cy="190" r="78" fill="none" stroke="#394860"/>')
        for slot in range(SLOTS):
            angle = 2 * math.pi * slot / SLOTS
            x, y = center + 78 * math.sin(angle), 190 - 78 * math.cos(angle)
            active = slot in pattern
            parts.append(f'<circle data-rhythm="{name}" data-slot="{slot}" cx="{x:.2f}" cy="{y:.2f}" r="{9 if active else 4}" fill="{color if active else muted}"><title>{name}: slot {slot}, {"hit" if active else "rest"}</title></circle>')
        text(center, 197, name, 25, color, 'middle')
        text(center, 296, 'gaps: ' + ' · '.join(map(str, gaps(pattern))), 16, color, 'middle')

    text(32, 340, 'At each delay, how many hits overlap their shifted copy?', 15)
    for d, count in enumerate(lags(PATTERNS[0])):
        x = 40 + 55 * d
        parts.append(f'<rect data-delay="{d}" data-count="{count}" x="{x}" y="{439-16*count}" width="35" height="{16*count}" rx="3" fill="#a99afa"/>')
        text(x + 17.5, 433 - 16 * count, str(count), 13, ink, 'middle')
        text(x + 17.5, 461, str(d), 13, muted, 'middle')
    text(32, 484, 'Circular delay in slots · same bars for A and B', 13, muted)
    return '\n'.join(parts + ['</svg>', ''])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--wav', action='store_true', help='write the combined WAV instead of SVG')
    mode.add_argument('--solo', choices=('A', 'B'), help='write two loops of just this rhythm as WAV')
    args = parser.parse_args()
    sys.stdout.buffer.write(audio(args.solo) if args.wav or args.solo else plate().encode('utf-8'))


if __name__ == '__main__':
    main()
