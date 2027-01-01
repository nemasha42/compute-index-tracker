"""Datasets from Silicon Data's box plots, regional panels and residual bars (individual research use).

Box plots give P10, P25, median, P75 and P90 per region; regional panels give quarterly
medians; residual charts print a value over every bar. Periods that include December 2026
are marked holdout: model code must not use them.
"""

from __future__ import annotations

import logging
import re
import struct
import subprocess
import sys
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

from cit_replica.sd_trace import (
    BLUE,
    MONTHS,
    SOURCE,
    Image,
    Scale,
    Text,
    _near,
    _runs,
    _write,
    fit_polyline,
    line_edges,
    plot_edges,
    read_text,
)

log = logging.getLogger(__name__)

TEAL = (11, 143, 162)
ORANGE = (208, 104, 16)
GPUS: dict[str, tuple[int, int, int]] = {"A100": TEAL, "H100": BLUE, "B200": ORANGE}
CHANNELS: dict[str, tuple[int, int, int]] = {"hyperscaler": TEAL, "neocloud": BLUE}
REGIONS = (
    "Africa",
    "Asia-Pacific",
    "Europe (excl. Nordics)",
    "Latin America",
    "Middle East",
    "Nordics",
    "North America",
)
QUARTERS = ("Q1-25", "Q2-25", "Q3-25", "Q4-25", "Q1-26", "Q2-26", "Q3-26", "Q4-26")
PANEL_WIDTH, PANEL_HEIGHT = 1600, 900


def read_box(mask: np.ndarray, top: int) -> tuple[float, float, float, float, float]:
    """Rows of P90, P75, median, P25 and P10 from one box's colour mask (rows offset by top)."""
    coverage = mask.sum(axis=1)
    width = int(coverage.max())
    columns = mask.sum(axis=0)
    upright = _runs(np.nonzero(columns > 0)[0].tolist())
    strokes = _runs(np.nonzero(coverage >= 0.5 * width)[0].tolist())
    nominal = min(b - a + 1 for a, b in strokes) if strokes else 1
    nominal = min(nominal, 5)
    centres: list[float] = []
    full: list[float] = []
    for a, b in strokes:
        height = b - a + 1
        found = (
            [a + (nominal - 1) / 2, b - (nominal - 1) / 2]
            if height > nominal * 1.4
            else [(a + b) / 2]
        )
        centres += found
        if coverage[a : b + 1].max() >= 0.9 * width:
            full += found
    if not full or not upright:
        raise ValueError("box outline not found")
    median = full[len(full) // 2] if len(full) >= 3 else full[0]
    return (
        top + centres[0],
        top + full[0],
        top + median,
        top + full[-1],
        top + centres[-1],
    )


def grid_scale(image: Image, items: list[Text]) -> Scale:
    """Dollar axis fitted on the gridlines themselves; boxes charts have no usable tick marks."""
    left = plot_edges(image)[0]
    ink = (image.rgb[:, left + 4 : left + 70].max(axis=2) < 250).sum(axis=1)
    points: list[tuple[float, float]] = []
    for item in items:
        match = re.fullmatch(r"\$(\d+(?:\.\d+)?|O)\s*[-–]?", item.t.strip())
        if not match or item.x + item.w >= left + 12:
            continue
        centre = int(item.y + item.h / 2)
        lines = _runs([y for y in range(centre - 10, centre + 11) if ink[y] >= 3])
        if lines:
            a, b = min(lines, key=lambda r: abs((r[0] + r[1]) / 2 - centre))
            points.append(((a + b) / 2, float(match.group(1).replace("O", "0"))))
    if len({v for _, v in points}) < 3:
        raise ValueError("fewer than three gridlines matched to labels")
    rows = np.array([r for r, _ in points])
    values = np.array([v for _, v in points])
    slope, intercept = np.polyfit(rows, values, 1)
    residual = np.abs((values - (intercept + slope * rows)) / slope).max()
    return Scale(float(slope), float(intercept), float(residual))


def boxes(path: Path, items: list[Text]) -> list[tuple[str, str, list[float]]]:
    """(region, GPU, [p10, p25, median, p75, p90]) for every box on a distribution chart."""
    image = Image(path)
    scale = grid_scale(image, items)
    if scale.residual_px > 1.5:
        raise ValueError(f"gridlines do not fit a straight axis ({scale.residual_px:.1f} px)")
    centres = {t.t.strip(): t.x + t.w / 2 for t in items if t.t.strip() in REGIONS and t.y > 1340}
    if len(centres) != len(REGIONS):
        raise ValueError(f"region labels read: {sorted(centres)}")
    left, right = plot_edges(image)
    out: list[tuple[str, str, list[float]]] = []
    for gpu, colour in GPUS.items():
        mask = _near(image, colour, 60)[600:1348, left:right]
        for a, b in _runs(np.nonzero(mask.sum(axis=0))[0].tolist()):
            if b - a < 20:
                continue
            p90, p75, median, p25, p10 = read_box(mask[:, a : b + 1], 600)
            middle = left + (a + b) / 2
            region = min(centres, key=lambda name: abs(centres[name] - middle))
            out.append((region, gpu, [scale.value(r) for r in (p10, p25, median, p75, p90)]))
    return out


class Panel(Image):
    """A cut-out of a screenshot, enlarged; by default one 1600x900 panel of a regional sheet."""

    def __init__(self, sheet: Image, column: int, row: int) -> None:
        part = sheet.rgb[
            row * PANEL_HEIGHT : (row + 1) * PANEL_HEIGHT,
            column * PANEL_WIDTH : (column + 1) * PANEL_WIDTH,
        ]
        self.rgb = part.repeat(2, axis=0).repeat(2, axis=1)
        self.height, self.width = self.rgb.shape[:2]

    @classmethod
    def crop(cls, image: Image, left: int, top: int, width: int, height: int) -> Panel:
        part = cls.__new__(cls)
        part.rgb = image.rgb[top : top + height, left : left + width].repeat(2, axis=0).repeat(2, axis=1)
        part.height, part.width = part.rgb.shape[:2]
        return part

    def save(self, path: Path) -> None:
        alpha = np.full((self.height, self.width, 1), 255, np.uint8)
        pixels = np.concatenate([self.rgb.astype(np.uint8), alpha], axis=2)
        raw = b"".join(b"\x00" + pixels[y].tobytes() for y in range(self.height))

        def chunk(kind: bytes, body: bytes) -> bytes:
            return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

        header = struct.pack(">IIBBBBB", self.width, self.height, 8, 6, 0, 0, 0)
        path.write_bytes(
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(raw, 1))
            + chunk(b"IEND", b"")
        )


def month_axis(items: list[Text]) -> tuple[float, float]:
    """(x of January 2025, pixels per month) from the month labels under a regional panel."""
    labels: list[tuple[float, int]] = []
    for item in sorted((t for t in items if 1360 < t.y < 1420), key=lambda t: t.x):
        match = re.fullmatch(r"([A-Z][a-z]{2})(?: (20\d\d))?|(20\d\d)", item.t.strip())
        if not match or (match.group(1) and match.group(1) not in MONTHS):
            continue
        month = MONTHS[match.group(1)] - 1 if match.group(1) else 0
        year = match.group(2) or match.group(3)
        if year:
            number = (int(year) - 2025) * 12 + month
        elif labels:
            number = labels[-1][1] + ((month - labels[-1][1]) % 12 or 12)
        else:
            continue
        labels.append((item.x + item.w / 2, number))
    if len(labels) < 2:
        raise ValueError("month axis not read")
    pitch, january = np.polyfit([n for _, n in labels], [x for x, _ in labels], 1)
    return float(january), float(pitch)


def quarterly(panel: Image, items: list[Text], colour: tuple[int, int, int]) -> dict[str, float]:
    """Quarterly values of one line on a regional panel (vertices at quarter starts).

    A panel's time axis spans only the quarters it has data for, and a line breaks where a
    quarter is missing, so each unbroken stretch is fitted on its own.
    """
    scale = grid_scale(panel, items)
    january, pitch = month_axis(items)
    other = [c for c in CHANNELS.values() if c != colour]
    edges = line_edges(panel, colour, other, [])
    if len(edges) < 20:
        return {}
    step = 3 * pitch
    stretches: list[list[int]] = []
    for column in sorted({int(e.column) for e in edges}):
        if stretches and column - stretches[-1][-1] < step / 4:
            stretches[-1].append(column)
        else:
            stretches.append([column])
    out: dict[str, float] = {}
    for columns in stretches:
        first = round((columns[0] - january) / step)
        last = round((columns[-1] - january) / step)
        if not 0 <= first < last < len(QUARTERS):
            continue
        start, end = january + 0.5 + first * step, january + 0.5 + last * step
        inside = [e for e in edges if columns[0] <= e.column <= columns[-1]]
        rows, _, _ = fit_polyline(inside, start, end, last - first, None)
        for n in range(last - first + 1):
            out[QUARTERS[first + n]] = scale.value(float(rows[n]))
    return dict(sorted(out.items(), key=lambda kv: QUARTERS.index(kv[0])))


def printed_last(items: list[Text]) -> dict[str, float]:
    """The headline value printed for each channel of a panel."""
    money = sorted(
        (t for t in items if 420 < t.y < 560 and re.match(r"\$\d+\.\d\d", t.t.strip())),
        key=lambda t: t.x,
    )
    out: dict[str, float] = {}
    for item in money:
        channel = "hyperscaler" if item.x < 300 else "neocloud"
        out.setdefault(channel, float(re.findall(r"\d+\.\d\d", item.t)[0]))
    return out


def bar_labels(path: Path, work: Path, reader: Path) -> list[Text]:
    """Extra reading of enlarged tiles of a bar chart; some labels are missed at full size."""
    image = Image(path)
    offsets = {f"{path.stem}_{x}.png": x for x in range(0, image.width - 400, 300)}
    for name, x in offsets.items():
        Panel.crop(image, x, 640, 500, 660).save(work / name)
    output = work / f"{path.stem}.jsonl"
    with output.open("w") as handle:
        subprocess.run([str(reader), *(str(work / n) for n in offsets)], stdout=handle, check=True)
    return [
        Text(t.t, offsets[name] + t.x / 2, 640 + t.y / 2, t.w / 2, t.h / 2)
        for name, items in read_text(output).items()
        if name in offsets
        for t in items
    ]


def residual_bars(items: list[Text]) -> dict[str, int]:
    """Value printed over each monthly bar, April 2025 to December 2026."""
    months = sorted(
        (t for t in items if 1360 < t.y < 1400 and t.t[:3] in MONTHS), key=lambda t: t.x
    )
    if len(months) < 5:
        raise ValueError("month axis not read")
    # Labels sit under every second bar: April 2025 first, then June, August and so on.
    centres = np.array([t.x + t.w / 2 for t in months[1:]])
    rough = float(np.diff(centres).min()) / 2
    steps = 2 + np.round((centres - centres[0]) / rough)
    pitch, april = np.polyfit(steps, centres, 1)
    seen: dict[str, Counter[int]] = {}
    for item in items:
        if not 640 < item.y < 1300:
            continue
        for match in re.finditer(r"\$(\d{1,2},\d{3})", item.t):
            value = int(match.group(1).replace(",", ""))
            centre = item.x + item.w * (match.start() + match.end()) / 2 / len(item.t)
            index = round((centre - april) / pitch)
            if 0 <= index <= 20:
                year, month = divmod(3 + index, 12)
                seen.setdefault(f"{2025 + year}-{month + 1:02d}", Counter())[value] += 1
    return {month: votes.most_common(1)[0][0] for month, votes in sorted(seen.items())}


def main(work: Path, reader: Path) -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    text = read_text()
    rows: list[list[str]] = []
    for path in sorted(SOURCE.glob("priceiq_dist_*.png")):
        _, _, channel, period = path.stem.split("_")
        try:
            found = boxes(path, text[path.name])
        except ValueError as error:
            log.error("%s: %s", path.stem, error)
            continue
        holdout = str(int(period in ("q4-26", "1y")))
        rows += [
            [period, channel, region, gpu, *(f"{v:.3f}" for v in values), holdout]
            for region, gpu, values in found
        ]
        log.info("%s boxes=%d", path.stem, len(found))
    _write(
        "priceiq_distribution",
        ["period", "channel", "region", "gpu", "p10", "p25", "median", "p75", "p90", "holdout"],
        rows,
    )

    work.mkdir(parents=True, exist_ok=True)
    panels: dict[str, Panel] = {}
    for gpu in GPUS:
        sheet = Image(SOURCE / f"priceiq_regional_8q_{gpu.lower()}.png")
        for row in range(sheet.height // PANEL_HEIGHT):
            for column in range(sheet.width // PANEL_WIDTH):
                name = f"{gpu}_{row}{column}.png"
                panels[name] = Panel(sheet, column, row)
                panels[name].save(work / name)
    with (work / "panels.jsonl").open("w") as handle:
        subprocess.run([str(reader), *(str(work / n) for n in panels)], stdout=handle, check=True)
    words = read_text(work / "panels.jsonl")
    rows, checks = [], []
    for name, panel in panels.items():
        items = words[name]
        title = next((t.t for t in items if t.y < 260 and re.search(r"[-–—] ?(A100|H100|B200)", t.t)), None)
        if title is None:
            log.error("%s: panel title not read", name)
            continue
        region = re.split(r" ?[-–—] ?(?=A100|H100|B200)", title)[0].strip()
        gpu = name.split("_")[0]
        printed = printed_last(items)
        for channel, colour in CHANNELS.items():
            try:
                series = quarterly(panel, items, colour)
            except ValueError as error:
                log.error("%s %s %s: %s", region, gpu, channel, error)
                continue
            rows += [
                [q, channel, region, gpu, f"{v:.3f}", str(int(q == "Q4-26"))] for q, v in series.items()
            ]
            if channel not in printed:
                continue
            if "Q4-26" in series:
                end = series["Q4-26"]
                checks.append([region, gpu, channel, f"{printed[channel]:.2f}", f"{end:.3f}"])
            # The printed headline replaces the traced latest quarter; an isolated latest
            # quarter is drawn as a dot only, so the headline is its only source.
            rows = [r for r in rows if r[:4] != ["Q4-26", channel, region, gpu]]
            rows.append(["Q4-26", channel, region, gpu, f"{printed[channel]:.3f}", "1"])
    _write("priceiq_regional_quarterly", ["quarter", "channel", "region", "gpu", "median", "holdout"], rows)
    _write("priceiq_regional_checks", ["region", "gpu", "channel", "printed_last", "traced_last"], checks)
    misses = [abs(float(t) - float(p)) for *_, p, t in checks]
    log.info(
        "regional points=%d checks=%d within_1.5_cents=%d worst=%.3f",
        len(rows),
        len(checks),
        sum(m <= 0.015 for m in misses),
        max(misses, default=float("nan")),
    )

    rows = []
    for path in sorted(SOURCE.glob("residual_*.png")):
        gpu = path.stem.split("_")[1].upper()
        try:
            bars = residual_bars(text[path.name] + bar_labels(path, work, reader))
        except (ValueError, KeyError) as error:
            log.error("%s: %s", path.stem, error)
            continue
        rows += [[gpu, month, str(v), str(int(month >= "2026-12"))] for month, v in bars.items()]
        log.info("%s months=%d", path.stem, len(bars))
    _write("residual_values", ["gpu", "month", "usd", "holdout"], rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
