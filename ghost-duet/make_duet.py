#!/usr/bin/env python3
"""Write a small stereo study or its exact arithmetic mono mix to stdout."""
import argparse
import io
import math
import struct
import sys
import wave

RATE = 24_000
BEAT = RATE // 2
# MIDI pitches; None leaves a breath in the melody.
MELODY = (69, 72, 76, None, 74, 72, 67, 69, 64, 67, 69, None)


def samples(melody=MELODY):
    for beat, pitch in enumerate(melody):
        freq = None if pitch is None else 440 * 2 ** ((pitch - 69) / 12)
        tick_freq = 860 if beat % 4 == 0 else 590
        for frame in range(BEAT):
            t = frame / RATE
            tick = 0
            if t < .075:
                phase = math.tau * tick_freq * t
                env = min(t / .003, (.075 - t) / .012, 1) * math.exp(-55 * t)
                tick = round(4800 * env * (math.sin(phase) + .25 * math.sin(2.7 * phase)))
            ghost = 0
            if freq is not None and .09 < t < .46:
                age = t - .09
                phase = math.tau * freq * age
                env = min(age / .055, (.46 - t) / .12, 1) * math.exp(-2 * age)
                ghost = round(11_000 * env * (math.sin(phase) + .28 * math.sin(2 * phase)))
            yield tick, ghost


def render(mono, delay_study=False):
    from collections import deque

    delay = deque([0] * (RATE // 1000)) if delay_study else None
    wav = io.BytesIO()
    with wave.open(wav, 'wb') as out:
        out.setparams((1 if mono else 2, 2, RATE, 0, 'NONE', 'not compressed'))
        pack = struct.Struct('<h' if mono else '<hh').pack
        frames = bytearray()
        for tick, ghost in samples():
            late_ghost = ghost
            if delay is not None:
                late_ghost = delay.popleft()
                delay.append(ghost)
            left, right = tick + ghost, tick - late_ghost
            frames.extend(pack(round((left + right) / 2)) if mono else pack(left, right))
        out.writeframes(frames)
    return wav.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mono', action='store_true', help='emit the mono fold-down instead')
    parser.add_argument('--delay-study', action='store_true',
                        help='delay only the right melody by one millisecond')
    args = parser.parse_args()
    sys.stdout.buffer.write(render(args.mono, args.delay_study))


if __name__ == '__main__':
    main()
