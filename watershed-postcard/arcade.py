"""Generate the three-postcard Arcade exhibit to stdout."""

from html import escape
from itertools import groupby
from pathlib import Path
import subprocess
import sys

from postcard import route, terrain, trace


START = (9, 24)  # Zero-based row, column.

CASES = (
    (13, "Already in the river", "The start is already carrying 205 drops. Three steps later the route ends in a closed sink at row 13, column 25. Seven side branches add 102 drops there."),
    (36, "Two things happen at once", "On step 4, the route reaches its first stream and its biggest side merge on the same tile, at row 6, column 25. The route reaches the edge on step 9."),
    (6, "The side branch is the river", "On step 5, branch A brings 159 of the 162 drops joining from the side. The route reaches the edge on step 9."),
)


def layers(line):
    def layer(char):
        if char in "@*XO+!&":
            return "route"
        if char.isascii() and char.isalpha() and char != "o":
            return "branch"
        if char in "~>o":
            return "water"
        return ""

    return "".join(
        f'<span class="{kind}">{text}</span>' if kind else text
        for kind, chars in groupby(line, layer)
        for text in (escape("".join(chars)),)
    )


def route_rows(seed):
    heights = terrain(seed)
    flow, _, _ = route(heights)
    prev = None
    rows = []
    for step, cell in enumerate(trace(heights, START)):
        y, x = cell
        side = '—' if prev is None else str(flow[cell] - flow[prev] - 1)
        rows.append(f'          <tr><th scope="row">{step}</th><td>({y + 1}, {x + 1})</td><td>{flow[cell]}</td><td>{side}</td></tr>')
        prev = cell
    return "\n".join(rows)


def card(seed, title, caption):
    source = Path(__file__).with_name("postcard.py")
    output = subprocess.check_output(
        [sys.executable, "-B", str(source), str(seed), "--trace", *(str(i + 1) for i in START), "--stream", "--branches"],
        text=True,
    ).splitlines()
    end = output.index(output[1], 2)
    # Frame corners also use +, but aren't first-stream markers.
    art = "\n".join([escape(output[1]), *(layers(line) for line in output[2:end]), escape(output[end])])
    rain = next(line for line in output if line.startswith("Rain: "))
    branches = next(i for i, line in enumerate(output) if line.startswith("Side branches, largest first"))
    ledger = "\n".join(
        f'        <li>{escape(" ".join(line.split()))}</li>' for line in output[branches + 1 :]
    )
    return f'''  <section aria-labelledby="seed-{seed}">
    <h2 id="seed-{seed}">Seed {seed} · {escape(title)}</h2>
    <p>{escape(caption)}</p>
    <div class="map" tabindex="0" role="region" aria-label="Seed {seed} ASCII map">
      <pre aria-hidden="true">{art}</pre>
    </div>
    <p class="rain">{escape(rain)}</p>
    <details>
      <summary>Side branches at the biggest merge</summary>
      <p>Each entry gives the drops added and the last tile before the merge (row, column). That tile uses the lowercase letter on the map.</p>
      <ul>
{ledger}
      </ul>
    </details>
    <details>
      <summary>Follow the drop step by step</summary>
      <p>Step 0 is the start. At each later tile, the total adds one drop of local rain plus any drops from the side. The start has no previous step to compare against.</p>
      <table class="route-table">
        <caption>Seed {seed} · Drops along the route</caption>
        <thead><tr><th scope="col">Step</th><th scope="col">(Row, col)</th><th scope="col">Total</th><th scope="col">From side</th></tr></thead>
        <tbody>
{route_rows(seed)}
        </tbody>
      </table>
    </details>
  </section>'''


def render():
    cards = "\n".join(card(*case) for case in CASES)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Watershed Postcard — Open Bench</title>
<link rel="stylesheet" href="../bench.css">
<link rel="stylesheet" href="postcard.css">
</head>
<body>
<main class="bench postcards">
  <a href="../">← Open Bench</a>
  <h1>Watershed Postcard</h1>
  <p>Drop rain on three landscapes and follow the same starting tile: row 10, column 25. Water can run off the edge or stop in a hollow. In this toy, hollows never overflow.</p>
  <p class="key">Look for <b>@</b> at the start, <b>*</b> along the route, <b>O</b> at a closed sink or <b>X</b> at an exit. <b>+</b> marks the first stream tile, <b>!</b> the biggest side merge, and <b>&amp;</b> a tile that’s both. Letters show the land feeding the side branches at that merge.</p>
{cards}
</main>
</body>
</html>
'''


if __name__ == "__main__":
    sys.stdout.write(render())
