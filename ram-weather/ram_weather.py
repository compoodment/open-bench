"""A read-only, dependency-free weather report for Linux memory headroom."""
import sys
from pathlib import Path

if __name__ == '__main__':
    path = Path(sys.argv[1] if len(sys.argv) > 1 else '/proc/meminfo')
    wanted = {'MemTotal', 'MemAvailable', 'SwapTotal', 'SwapFree'}
    try:
        mem = {}
        for line in path.read_text().splitlines():
            key, _, value = line.partition(':')
            if key in wanted:
                mem[key] = int(value.split()[0])
        headroom = 100 * mem['MemAvailable'] // mem['MemTotal']
        swap = (mem['SwapTotal'] - mem['SwapFree']) // 1024
    except (OSError, ValueError, IndexError, KeyError, ZeroDivisionError) as error:
        sys.exit(f'RAM weather unavailable: {error}')
    sky = 'CLEAR' if headroom >= 50 else 'OVERCAST' if headroom >= 25 else 'FOG'
    print(f'RAM weather: {sky} | {headroom}% available | swap used: {swap} MiB')
