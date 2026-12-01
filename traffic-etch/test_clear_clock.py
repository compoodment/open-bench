import itertools
import unittest
import xml.etree.ElementTree as ET

from clear_clock import forecast, render
from jam_peel import START


def road_simulation(bits):
    """Step individual road occupancies using bit arithmetic, not marker rules."""
    n = len(bits)
    width = (1 << n) - 1
    road = int(bits[::-1], 2)

    def right(value):
        return (value >> 1) | ((value & 1) << (n - 1))

    def left(value):
        return ((value << 1) & width) | (value >> (n - 1))

    def slots(value):
        return [i for i in range(n) if value & (1 << i)]

    meetings = []
    clear = 0 if not road & right(road) else None
    for tick in range(1, n + 1):
        cars = road & right(road)
        empty = width ^ road
        gaps = empty & right(empty)
        moving = road & ~right(road)
        road = (road ^ moving) | left(moving)
        blocked = road & right(road)
        empty = width ^ road
        missing_car = right(cars) & ~blocked
        missing_gap = left(gaps) & ~(empty & right(empty))
        if missing_car != missing_gap:
            raise AssertionError((bits, tick, missing_car, missing_gap))
        meetings.extend((tick, (i - tick) % n, (i + tick) % n) for i in slots(missing_car))
        if clear is None and not blocked:
            clear = tick
    # After n ticks the comoving car labels coincide with road slots again.
    return clear, sorted(meetings), slots(road & right(road))


class ClearingClockTest(unittest.TestCase):
    def test_every_small_ring(self):
        for n in range(2, 13):
            for values in itertools.product('01', repeat=n):
                bits = ''.join(values)
                clear, meetings, remaining = forecast(bits)
                measured = (clear, [(m.tick, m.gap, m.car) for m in meetings], remaining)
                self.assertEqual(measured, road_simulation(bits), bits)

    def test_plate_matches_road_simulation(self):
        clear, meetings, _ = road_simulation(START)
        svg = ET.fromstring(render())
        plotted = sorted(tuple(int(el.get('data-' + key)) for key in ('tick', 'gap', 'car'))
                         for el in svg.iter() if 'data-tick' in el.attrib)
        self.assertEqual(plotted, meetings)
        self.assertEqual(meetings[-1], (9, 3, 21))
        for kind in ('00', '11'):
            plotted = sorted(int(el.get('data-slot')) for el in svg.iter() if el.get('data-kind') == kind)
            self.assertEqual(plotted, [i for i in range(len(START))
                                      if (START + START[0])[i:i+2] == kind])
        self.assertIn(f'ALL CARS CAN MOVE AT TICK {clear}', ''.join(svg.itertext()))

    def test_rotated_example_wraps_without_changing_the_clock(self):
        half = len(START) // 2
        clear, meetings, remaining = forecast(START[half:] + START[:half])
        self.assertEqual([m.tick for m in meetings], [1, 2, 4, 5, 8, 9])
        self.assertEqual((clear, meetings[-1].gap, meetings[-1].car, remaining), (9, 19, 5, []))


if __name__ == '__main__':
    unittest.main()
