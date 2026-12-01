import io
from pathlib import Path
import struct
import unittest
import wave
import xml.etree.ElementTree as ET

from double_audio import render

HERE = Path(__file__).parent


class DoubleAudioTest(unittest.TestCase):
    def test_recording_matches_the_diagram(self):
        output = io.BytesIO()
        render(output)
        self.assertEqual(output.getvalue(), (HERE / 'double-meter.wav').read_bytes())
        output.seek(0)
        with wave.open(output, 'rb') as audio:
            self.assertEqual(audio.getparams()[:4], (2, 2, 16000, 152 * 1280))
            frames = audio.readframes(audio.getnframes())
        self.assertNotEqual(frames, bytes(len(frames)))
        slot = 1280 * 4
        silence = bytes(slot)
        diagram = ET.parse(HERE / 'double-meter.svg')
        ns = {'s': 'http://www.w3.org/2000/svg'}
        tones = {}
        for name, first in (('A', 0), ('B', 80)):
            group = diagram.find(f'.//s:g[@data-rhythm="{name}"]', ns)
            expected = {}
            for track in ('even', 'odd'):
                for dot in group.findall(f's:g[@data-track="{track}"]/s:circle[@r="5"]', ns):
                    expected[int(dot.get('data-slot'))] = track
            for i in range(72):
                sample = frames[(first + i) * slot:(first + i + 1) * slot]
                track = expected.get(i % 36)
                if track is None:
                    self.assertEqual(sample, silence)
                else:
                    self.assertNotEqual(sample, silence)
                    self.assertEqual(sample, tones.setdefault(track, sample))
        self.assertEqual(frames[72 * slot:80 * slot], silence * 8)
        for track, loud in (('even', 0), ('odd', 1)):
            self.assertEqual(tones[track][:4], bytes(4))
            self.assertEqual(tones[track][-4:], bytes(4))
            frames = list(struct.iter_unpack('<hh', tones[track]))
            self.assertTrue(all(f[1 - loud] == f[loud] // 3 for f in frames))
            self.assertGreater(max(abs(sum(f)) for f in frames), 5000)
            self.assertLess(max(abs(v) for f in frames for v in f), 10000)
