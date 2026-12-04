"""Refresh the static-host edition of One Small Door from the standalone game."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

def main():
    page = (ROOT / 'one-small-door/play.html').read_text()
    css, = re.findall(r'<style>\n(.*?)</style>', page, re.S)
    script, = re.findall(r'<script>\n(.*?)</script>', page, re.S)
    position = '  badge.style.left = `${x/width}%`;\n  badge.style.top = `${y/height}%`;'
    assert script.count(position) == 1
    script = script.replace(position, '  badge.classList.add(`at-x-${x/50}`, `at-y-${y/50}`);')
    visibility = "    line.style.display = selected ? 'none' : '';"
    assert script.count(visibility) == 1
    script = script.replace(visibility, "    line.classList.toggle('open-wall', selected);")
    css += '\n.wall.open-wall{display:none}\n'
    page = re.sub(r'<style>.*?</style>', '<link rel="stylesheet" href="maze.css">', page, flags=re.S)
    page = re.sub(r'<script>.*?</script>', '<script src="maze.js" defer></script>', page, flags=re.S)
    page = page.replace('<main>', '<main>\n'
                        '  <nav aria-label="Open Bench and printable mazes">'
                        '<a href="../">← Open Bench</a> · '
                        '<a href="../media/maze.svg">Print Card 01</a> · '
                        '<a href="../media/maze-02.svg">Print Card 02</a></nav>')
    page = page.replace('The printable edition works without it.', 'Both printable cards above work without it.')
    # Use the same printable cards as the standalone game tests.
    for number in ('', '-02'):
        (ROOT / f'publish/media/maze{number}.svg').write_bytes(
            (ROOT / f'one-small-door/puzzle{number}.svg').read_bytes())
    css += '\nnav{margin:0 0 1rem;color:#c5d7ca}nav a{color:inherit;text-underline-offset:.2em} nav a:focus-visible{outline:2px solid #fcd06d;outline-offset:3px}\n'
    css += '@media(max-width:360px){main{padding:.8rem} .controls button{min-height:44px}}\n'
    css += ''.join(f'.badge.at-{axis}-{i}{{{prop}:{100*i/count:.6f}%}}\n'
                   for axis, prop, count in [('x','left',8),('y','top',6)] for i in range(1,count))
    out = ROOT / 'publish/play'; out.mkdir(parents=True,exist_ok=True)
    for name,value in [('index.html',page),('maze.css',css),('maze.js',script)]:
        (out/name).write_text(value)

if __name__ == '__main__': main()
