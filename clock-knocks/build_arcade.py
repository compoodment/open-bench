"""Split the standalone Clock Knocks toy into the Arcade's static layout."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def assets(source):
    css = re.findall(r'<style>\n(.*?)</style>', source, re.S)
    scripts = re.findall(r'<script(?: id="engine")?>\n(.*?)</script>', source, re.S)
    if len(css) != 1 or len(scripts) != 2:
        raise ValueError('Expected one stylesheet and two script blocks')
    html = source.replace(f'<style>\n{css[0]}</style>', '<link rel="stylesheet" href="clock.css">')
    html = re.sub(r'<script(?: id="engine")?>\n.*?</script>\n', '', html, flags=re.S)
    html = html.replace('</body>', '<script src="clock.js"></script>\n</body>')
    html = html.replace('<main>', '<main>\n  <a class="back" href="../">← Open Bench</a>')
    styles = css[0].replace('repeat(var(--slots),', 'repeat(24,')
    styles += '.score.long-loop { grid-template-columns: repeat(42, minmax(0, 1fr)); }\n.back { color: #93dfcf; }\n'
    js = ''.join(scripts).replace("score.style.setProperty('--slots', slots.length);", "score.classList.toggle('long-loop', slots.length === 42);")
    return {'index.html': html, 'clock.css': styles, 'clock.js': js}


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='check the checked-in assets without writing')
    args = parser.parse_args()
    root = ROOT.parent
    output = root / 'publish' / 'clock-knocks'
    if output.resolve() != output:
        parser.error('refusing symlinked output directory')
    if not args.check:
        output.mkdir(exist_ok=True)
    for name, content in assets((ROOT / 'listen.html').read_text(encoding='utf-8')).items():
        path = output / name
        if path.is_symlink():
            parser.error(f'refusing symlinked asset: {name}')
        if args.check:
            if path.read_bytes() != content.encode('utf-8'):
                parser.error(f'out of date: {name}')
        else:
            path.write_bytes(content.encode('utf-8'))
    print('Checked three Clock Knocks assets' if args.check else 'Built three Clock Knocks assets')


if __name__ == '__main__':
    main()
