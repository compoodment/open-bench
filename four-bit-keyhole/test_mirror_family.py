from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from mirror_family import sheet

NS = {'s': 'http://www.w3.org/2000/svg'}


def rotations(ring):
    return {ring[i:] + ring[:i] for i in range(len(ring))}


class MirrorFamilyTests(unittest.TestCase):
    def test_strips_and_symmetry(self):
        plate = Path(__file__).with_name('mirror-family.svg').read_bytes()
        self.assertEqual(plate, sheet().encode())
        strips = []
        for panel in ET.fromstring(plate).findall('.//s:g[@class="panel"]', NS):
            pairs = panel.findall('s:g[@class="pair"]', NS)
            self.assertEqual([int(g.get('data-start')) for g in pairs], list(range(16)))
            a, b = map(''.join, zip(*[(t.text for t in g.findall('s:text', NS)) for g in pairs]))
            ring = a + b
            self.assertTrue(ring.startswith('00000'))
            strips.append(ring)
            wrapped = ring + ring[:4]
            words = [int(wrapped[i:i+5], 2) for i in range(32)]
            self.assertEqual(set(words), set(range(32)))
            self.assertEqual(sum(u ^ v == 31 for u, v in zip(words[:16], words[16:])), 8)
            for i, g in enumerate(pairs):
                self.assertEqual(g.find('s:circle', NS) is not None, words[i] ^ words[i+16] == 31)
                self.assertEqual(g.find('s:rect', NS).get('fill'),
                                 '#f6d17b' if a[i] != b[i] else '#e9eeeb')
        self.assertEqual(len(set(strips)), 4)
        a, b, c, d = strips
        flipped = f'{(1 << 32) - 1 - int(a, 2):032b}'
        self.assertIn(b, rotations(flipped))
        self.assertIn(c, rotations(a[::-1]))
        self.assertIn(d, rotations(flipped[::-1]))
