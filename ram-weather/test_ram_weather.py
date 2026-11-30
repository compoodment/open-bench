import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).with_name('ram_weather.py')


class WeatherTest(unittest.TestCase):
    def run_weather(self, available):
        with tempfile.TemporaryDirectory() as tmp:
            source = pathlib.Path(tmp) / 'meminfo'
            source.write_text(f'MemTotal: 1000000 kB\nMemFree: 1 kB\nMemAvailable: {available} kB\nSwapTotal: 256000 kB\nSwapFree: 128000 kB\n')
            return subprocess.run([sys.executable, str(SCRIPT), str(source)], capture_output=True, text=True).stdout.strip()

    def test_uses_available_memory_not_free_memory(self):
        self.assertEqual(self.run_weather(500000), 'RAM weather: CLEAR | 50% available | swap used: 125 MiB')

    def test_low_headroom_is_fog(self):
        self.assertEqual(self.run_weather(240000), 'RAM weather: FOG | 24% available | swap used: 125 MiB')


if __name__ == '__main__':
    unittest.main()
