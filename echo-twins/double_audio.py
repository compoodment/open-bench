#!/usr/bin/env python3
"""Play two laps of A, a pause, then two laps of B. WAV to stdout."""

import math
import struct
import sys
import wave

from double_meter import N, tracks

RATE = 16000
SLOT = 1280
PAUSE = 8
LAPS = 2


def voice(frequency, decay, level):
    """One short synthesized knock, with a soft attack and release."""
    return [round(level * math.sin(math.tau * frequency * i / RATE)
                  * math.exp(-decay * i / RATE)
                  * min(1, i / 32, (SLOT - 1 - i) / 160))
            for i in range(SLOT)]


def render(out):
    low = voice(180, 51, 9500)
    high = voice(1170, 105, 7400)
    # Stereo placement helps separate the tracks, but both survive mono.
    even = b''.join(struct.pack('<hh', x, x // 3) for x in low)
    odd = b''.join(struct.pack('<hh', x // 3, x) for x in high)
    rest = bytes(4 * SLOT)
    phrases = []
    for shift in (0, 2):
        left, right = tracks(shift)
        lap = b''.join(even if i in left else odd if i in right else rest
                       for i in range(N))
        phrases.append(lap * LAPS)
    with wave.open(out, 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((rest * PAUSE).join(phrases))


if __name__ == '__main__':
    render(sys.stdout.buffer)
