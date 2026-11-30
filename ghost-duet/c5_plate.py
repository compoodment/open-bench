#!/usr/bin/env python3
"""Ghost Duet listening plate: the same tick and C5, in an A–B–A mono mix."""
import io
from itertools import islice
import struct
import sys
import wave

from make_duet import BEAT, MELODY, RATE, samples

# 1 ms, then about two periods of C5, then back to 1 ms.
DELAYS = (24, 92, 24)
REPEATS = 2


def render():
    start = MELODY.index(72) * BEAT
    beat = list(islice(samples(), start, start + BEAT))
    sections = []
    for delay in DELAYS:
        delayed = [0] * delay + [note for _, note in beat]
        mixed = (tick + round((note - delayed[i]) / 2)
                 for i, (tick, note) in enumerate(beat))
        sections.append(struct.pack(f'<{BEAT}h', *mixed) * REPEATS)
    wav = io.BytesIO()
    with wave.open(wav, 'wb') as out:
        out.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        out.writeframes((b'\0\0' * BEAT).join(sections))
    return wav.getvalue()


if __name__ == '__main__':
    sys.stdout.buffer.write(render())
