#!/usr/bin/env python3
"""Write an octave cancellation study to stdout: reference, 46, 92 samples."""
import io
import struct
import sys
import wave

from make_duet import BEAT, RATE, samples


def render():
    # Take both notes from beat index 1 so their tick is identical.
    pairs = [list(samples((None, pitch)))[BEAT:] for pitch in (72, 60)]
    sections = []
    for delay in (None, 46, 92):
        frames = []
        for beat in pairs:
            for i, (tick, note) in enumerate(beat):
                late = beat[i - delay][1] if delay is not None and i >= delay else 0
                residual = note if delay is None else round((note - late) / 2)
                frames.append(tick + residual)
        sections.append(struct.pack(f'<{len(frames)}h', *frames))
    wav = io.BytesIO()
    with wave.open(wav, 'wb') as out:
        out.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        out.writeframes((b'\0\0' * BEAT).join(sections))
    return wav.getvalue()


if __name__ == '__main__':
    sys.stdout.buffer.write(render())