"""Split the standalone Clock Knocks toy into the Arcade's static layout."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def split_assets(source, stem):
    css = re.findall(r'<style>\n(.*?)</style>', source, re.S)
    scripts = re.findall(r'<script(?: id="engine")?>\n(.*?)</script>', source, re.S)
    if len(css) != 1 or len(scripts) != 2:
        raise ValueError('Expected one stylesheet and two script blocks')
    html = source.replace(f'<style>\n{css[0]}</style>', f'<link rel="stylesheet" href="{stem}.css">')
    html = re.sub(r'<script(?: id="engine")?>\n.*?</script>\n', '', html, flags=re.S)
    html = html.replace('</body>', f'<script src="{stem}.js"></script>\n</body>')
    html = html.replace('<main>', '<main>\n  <a class="back" href="../">← Open Bench</a>')
    return html, css[0], ''.join(scripts)


def assets(source, companion):
    html, styles, js = split_assets(source, 'clock')
    html = html.replace(
        '  <noscript>',
        '  <p><a class="back" href="predict.html">Try the silent challenge</a>: predict where the taps meet.</p>\n  <noscript>',
    )
    styles = styles.replace('repeat(var(--slots),', 'repeat(24,')
    styles += '.score.long-loop { grid-template-columns: repeat(42, minmax(0, 1fr)); }\n.back { color: #93dfcf; }\n'
    js = js.replace("score.style.setProperty('--slots', slots.length);", "score.classList.toggle('long-loop', slots.length === 42);")

    quiz, quiz_css, quiz_js = split_assets(companion, 'predict')

    quiz = quiz.replace('href="listen.html">Clock Knocks</a> (download that file too if playing offline)',
                        'href="./">Clock Knocks</a>')
    return {'index.html': html, 'clock.css': styles, 'clock.js': js,
            'predict.html': quiz, 'predict.css': quiz_css, 'predict.js': quiz_js}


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
    bundle = assets(*[(ROOT / name).read_text(encoding='utf-8') for name in ('listen.html', 'predict.html')])
    for name, content in bundle.items():
        path = output / name
        if path.is_symlink():
            parser.error(f'refusing symlinked asset: {name}')
        if args.check:
            if path.read_bytes() != content.encode('utf-8'):
                parser.error(f'out of date: {name}')
        else:
            path.write_bytes(content.encode('utf-8'))
    print(f'{"Checked" if args.check else "Built"} {len(bundle)} Clock Knocks assets')


if __name__ == '__main__':
    main()
