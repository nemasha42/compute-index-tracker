"""Build the local page: published index values beside the replica (individual research use).

Writes private/page/index.html, which is git-ignored and never published. Silicon Data and
Compute Desk are drawn only to 30 November: later days are kept unseen for the test.
"""

import html
import json
import logging
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from cit_replica import sd_data
from cit_replica.ceiling import FIRST, LAST, ORNN_LAST, ROOT, VALUES, Daily, desk_target
from cit_replica.levels_ornn import target
from cit_replica.ornn_data import load_target
from cit_replica.vast_holdout import KEY, scores
from cit_replica.vast_ornn import INDEXES
from cit_replica.vast_refine import mean3

LOG = logging.getLogger(__name__)
OUT = ROOT / "private" / "page" / "index.html"
WIDTH, HEIGHT, LEFT, BOTTOM, TOP = 900, 260, 44, 24, 10
OTHERS = ("SDH100RT", "SDA100RT", "SDB200RT", "DESKH100", "DESKH200", "DESKB200")

Lines = dict[str, list[float | None]]

STYLE = """
:root{color-scheme:light dark;--bg:#fff;--ink:#191919;--muted:#666;--grid:#e4e4e4;
--published:#257de0;--replica:#f47230}
@media (prefers-color-scheme:dark){:root{--bg:#191919;--ink:#efefef;--muted:#9c9c9c;
--grid:#383838;--published:#338ced;--replica:#e76624}}
body{background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,sans-serif;
max-width:940px;margin:24px auto;padding:0 16px}
h1{font-size:22px}h2{font-size:17px;margin:28px 0 4px}
p.note,.key,td,th,text{color:var(--muted);font-size:13px}
text{fill:var(--muted)}figure{margin:0;overflow-x:auto}svg{width:100%;min-width:680px;height:auto;display:block}
table{border-collapse:collapse}td,th{padding:3px 14px 3px 0;text-align:left;color:var(--ink)}
.line{fill:none;stroke-width:2}.published{stroke:var(--published)}.replica{stroke:var(--replica)}
.grid{stroke:var(--grid)}.unseen{fill:var(--grid);opacity:.45}.cross{stroke:var(--muted)}
.swatch{display:inline-block;width:14px;height:3px;vertical-align:middle;margin:0 5px 0 12px}
"""

SCRIPT = """
for (const box of document.querySelectorAll("figure")) {
  const data = JSON.parse(box.querySelector("script").textContent);
  const svg = box.querySelector("svg"), cross = box.querySelector(".cross");
  const out = box.querySelector("output");
  svg.addEventListener("pointermove", e => {
    const r = svg.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width * data.width;
    let i = 0;
    data.x.forEach((v, k) => { if (Math.abs(v - x) < Math.abs(data.x[i] - x)) i = k; });
    cross.setAttribute("x1", data.x[i]); cross.setAttribute("x2", data.x[i]);
    cross.style.visibility = "visible";
    out.textContent = data.days[i] + "  " + Object.entries(data.lines).map(
      ([name, v]) => name + " " + (v[i] === null ? "no data" : "$" + v[i].toFixed(2))).join("  ");
  });
}
"""


def path(x: list[float], values: list[float | None], low: float, high: float) -> str:
    """An SVG path that breaks where a value is missing."""
    parts, pen = [], "M"
    for px, value in zip(x, values, strict=True):
        if value is None:
            pen = "M"
            continue
        py = TOP + (high - value) / (high - low) * (HEIGHT - TOP - BOTTOM)
        parts.append(f"{pen}{px:.1f} {py:.1f}")
        pen = "L"
    return " ".join(parts)


def chart(title: str, days: list[date], lines: Lines, unseen: date | None = None) -> str:
    """One figure with a shared dollar axis; `unseen` shades the days from that date."""
    seen = [v for values in lines.values() for v in values if v is not None]
    low, high = min(seen) * 0.95, max(seen) * 1.05
    span = max((days[-1] - days[0]).days, 1)
    x = [LEFT + (d - days[0]).days / span * (WIDTH - LEFT - 6) for d in days]
    body = []
    if unseen is not None and unseen <= days[-1]:
        start = LEFT + (unseen - days[0]).days / span * (WIDTH - LEFT - 6)
        body.append(f'<rect class="unseen" x="{start:.1f}" y="{TOP}" '
                    f'width="{WIDTH - 6 - start:.1f}" height="{HEIGHT - TOP - BOTTOM}"/>')
    for value in np.linspace(low, high, 4):
        y = TOP + (high - value) / (high - low) * (HEIGHT - TOP - BOTTOM)
        body.append(f'<line class="grid" x1="{LEFT}" x2="{WIDTH - 6}" y1="{y:.1f}" y2="{y:.1f}"/>'
                    f'<text x="0" y="{y + 4:.1f}">${value:.2f}</text>')
    body.append(f'<text x="{LEFT}" y="{HEIGHT - 6}">{days[0]:%d %b %Y}</text>'
                f'<text x="{WIDTH - 6}" y="{HEIGHT - 6}" text-anchor="end">{days[-1]:%d %b %Y}</text>')
    for name, values in lines.items():
        body.append(f'<path class="line {name}" d="{path(x, values, low, high)}"/>')
    body.append(f'<line class="cross" y1="{TOP}" y2="{HEIGHT - BOTTOM}" style="visibility:hidden"/>')
    data = json.dumps({"width": WIDTH, "x": x, "days": [d.isoformat() for d in days],
                       "lines": lines})
    keys = "".join(f'<span class="swatch" style="background:var(--{n})"></span>{n}' for n in lines)
    return (f'<figure><h2>{html.escape(title)}</h2><div class="key">{keys}</div>'
            f'<svg viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{html.escape(title)}">'
            f'{"".join(body)}</svg><output class="key">Point at the chart to read a day.</output>'
            f'<script type="application/json">{data}</script></figure>')


def ornn(name: str, model: str) -> tuple[str, str]:
    """Chart and table row for an Ornn index and the frozen Vast.ai rule."""
    first_unseen = ORNN_LAST + timedelta(1)
    history: Daily = dict(target(name))
    unseen = {d: v for d, v in load_target(VALUES / "ornn_public.csv", name, "public").items()
              if d >= first_unseen}
    history.update(unseen)
    days = sorted(history)
    level = mean3(model, KEY, days, 0, 24)
    replica = [round(float(v), 4) if np.isfinite(v) else None for v in level]
    error, corr, count = scores(mean3(model, KEY, sorted(unseen), 0, 24), unseen)
    verdict = "meets target" if error <= 0.01 and corr >= 0.9 else "target not met"
    row = (f"<tr><td>{name}</td><td>{error:.2%}</td><td>{corr:.2f}</td>"
           f"<td>{count} days from {min(unseen):%d %b}</td><td>{verdict}</td></tr>")
    figure = chart(f"{name}: published and replica", days,
                   {"published": [history[d] for d in days], "replica": replica}, first_unseen)
    return figure, row


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    figures, rows = [], []
    for name, model in INDEXES.items():
        figure, row = ornn(name, model)
        figures.append(figure)
        rows.append(row)
    for name in OTHERS:
        history = (desk_target(name) if name.startswith("DESK")
                   else sd_data.published(name, (FIRST, LAST), VALUES))
        days = sorted(history)
        figures.append(chart(f"{name}: published only, no working replica", days,
                             {"published": [history[d] for d in days]}))
        rows.append(f"<tr><td>{name}</td><td>-</td><td>-</td><td>-</td>"
                    "<td>no working replica</td></tr>")
    page = (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>Compute indexes (individual use)</title><style>{STYLE}</style></head><body>"
        "<h1>Compute indexes: published and replica</h1>"
        "<p><strong>For individual research use only.</strong> Published values belong to their "
        "publishers. Do not share or publish this page.</p>"
        "<table><tr><th>Index</th><th>Error (target 1% or less)</th>"
        "<th>Daily moves match (target 0.9 or more)</th><th>Unseen days</th><th>Verdict</th></tr>"
        f"{''.join(rows)}</table>"
        '<p class="note">Shaded area: days the Ornn rule had not seen when it was fixed. '
        "Silicon Data and Compute Desk are drawn to 30 November only; later days are kept "
        "unseen for testing.</p>"
        f"{''.join(figures)}<script>{SCRIPT}</script></body></html>"
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page)
    LOG.info("wrote %s", OUT.relative_to(Path(ROOT)))


if __name__ == "__main__":
    main()
