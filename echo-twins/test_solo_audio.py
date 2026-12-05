import io
import unittest
import wave

import twins


def read_wav(data):
    with wave.open(io.BytesIO(data), 'rb') as wav:
        return (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()), wav.readframes(wav.getnframes())


class SoloAudioTests(unittest.TestCase):
    def test_solos_match_first_two_loops_of_each_combined_section(self):
        combined_format, combined = read_wav(twins.audio())
        slot_bytes = twins.STEP * 2
        loop_bytes = twins.SLOTS * slot_bytes
        b_start = twins.REPEATS * loop_bytes + 4 * slot_bytes
        for name, start in (('A', 0), ('B', b_start)):
            with self.subTest(name=name):
                solo_format, solo = read_wav(twins.audio(name))
                self.assertEqual(solo_format, combined_format)
                self.assertEqual(len(solo), 2 * loop_bytes)
                self.assertEqual(solo[:loop_bytes], solo[loop_bytes:])
                self.assertEqual(solo, combined[start:start + 2 * loop_bytes])

    def test_solos_have_the_intended_knock_positions(self):
        for name, expected in (('A', [0, 1, 3, 7]), ('B', [0, 1, 4, 6])):
            with self.subTest(name=name):
                _, solo = read_wav(twins.audio(name))
                slot_bytes = twins.STEP * 2
                active = [i for i in range(2 * twins.SLOTS)
                          if any(solo[i * slot_bytes:(i + 1) * slot_bytes])]
                self.assertEqual(active, expected + [i + twins.SLOTS for i in expected])