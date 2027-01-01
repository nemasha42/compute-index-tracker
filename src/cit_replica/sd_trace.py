"""Turn saved Silicon Data chart images into datasets (approximate, individual research use).

Text on each image (axis labels, date range, printed high/low/last) is read with
scripts/ocr.swift into private/values/sd_traced/ocr.jsonl. The axis labels calibrate the
value axis; the drawn line is then fitted as a polyline with one vertex per day (per
quarter month on curve charts) whose stroke reproduces the sub-pixel top and bottom edges
seen in every pixel column. Dates from 2026-12-01 stay holdout: they are written and
marked, and model code must not use them.
"""

from __future__ import annotations

import csv
import datetime as dt
import itertools
import json
import logging
import math
import re
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

log = logging.getLogger(__name__)

SOURCE = Path("private/raw/silicondata_trial")
OUTPUT = Path("private/values/sd_traced")
TEXT = OUTPUT / "ocr.jsonl"
HOLDOUT = dt.date(2026, 12, 1)
BLUE = (46, 99, 230)
SNAPSHOTS: dict[str, tuple[int, int, int]] = {
    "2026-12-30": (11, 143, 162),
    "2026-11-30": BLUE,
    "2026-09-30": (208, 104, 16),
    "2026-06-30": (123, 63, 228),
    "2025-12-30": (201, 40, 107),
}
MONTHS = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


class Image:
    """8-bit RGBA, non-interlaced PNG."""

    def __init__(self, path: Path) -> None:
        data = path.read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"{path}: not a PNG")
        position, packed = 8, b""
        self.width = self.height = 0
        while position < len(data):
            (length,), kind = struct.unpack(">I", data[position : position + 4]), data[position + 4 : position + 8]
            body = data[position + 8 : position + 8 + length]
            if kind == b"IHDR":
                self.width, self.height, depth, colour, _, _, interlace = struct.unpack(">IIBBBBB", body)
                if (depth, colour, interlace) != (8, 6, 0):
                    raise ValueError(f"{path}: unsupported PNG layout")
            elif kind == b"IDAT":
                packed += body
            position += 12 + length
        rows = self._unfilter(zlib.decompress(packed))
        self.rgb = np.frombuffer(b"".join(bytes(r) for r in rows), np.uint8).reshape(
            self.height, self.width, 4
        )[:, :, :3].astype(np.int16)

    def _unfilter(self, raw: bytes) -> list[bytearray]:
        stride = self.width * 4
        rows: list[bytearray] = []
        previous = bytearray(stride)
        for number in range(self.height):
            offset = number * (stride + 1)
            method = raw[offset]
            row = bytearray(raw[offset + 1 : offset + 1 + stride])
            if method:
                for i in range(stride):
                    left = row[i - 4] if i >= 4 else 0
                    up = previous[i]
                    if method == 1:
                        add = left
                    elif method == 2:
                        add = up
                    elif method == 3:
                        add = (left + up) // 2
                    else:
                        corner = previous[i - 4] if i >= 4 else 0
                        guess = left + up - corner
                        a, b, c = abs(guess - left), abs(guess - up), abs(guess - corner)
                        add = left if a <= b and a <= c else up if b <= c else corner
                    row[i] = (row[i] + add) & 255
            rows.append(row)
            previous = row
        return rows


@dataclass(frozen=True)
class Text:
    t: str
    x: float
    y: float
    w: float
    h: float


def read_text(path: Path = TEXT) -> dict[str, list[Text]]:
    out: dict[str, list[Text]] = {}
    with path.open() as handle:
        for line in handle:
            record = json.loads(line)
            out[record["file"]] = [Text(i["t"], i["x"], i["y"], i["w"], i["h"]) for i in record["items"]]
    return out


def _runs(values: list[int]) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for v in values:
        if out and v - out[-1][1] <= 1:
            out[-1] = (out[-1][0], v)
        else:
            out.append((v, v))
    return out


def _grey(image: Image) -> np.ndarray:
    high, low = image.rgb.max(axis=2), image.rgb.min(axis=2)
    return (high < 235) & (high - low < 45) & (low > 120)


def plot_edges(image: Image) -> tuple[int, int]:
    """Left and right end of the time-axis baseline."""
    grey = _grey(image)
    for y in range(1300, 1380):
        columns = (np.nonzero(grey[y, 150:3000])[0] + 150).tolist()
        longest = max(_runs(columns), key=lambda r: r[1] - r[0], default=(0, 0))
        if longest[1] - longest[0] > 1500:
            return longest
    raise ValueError("time-axis baseline not found")


@dataclass(frozen=True)
class Scale:
    slope: float
    intercept: float
    residual_px: float

    def value(self, row: float) -> float:
        return self.intercept + self.slope * row


def value_scale(image: Image, items: list[Text]) -> Scale:
    """Fit value = intercept + slope * pixel row from the axis labels and their tick marks."""
    left, right = plot_edges(image)
    labels: list[tuple[float, float, bool]] = []
    for item in items:
        match = re.fullmatch(r"(?:[-–] )?\$?(\d+(?:\.\d+)?)\s*[-–]?", item.t.strip())
        if match and 640 < item.y < 1320 and (item.x + item.w < left + 12 or item.x > right - 12):
            labels.append((float(match.group(1)), item.y + item.h / 2, item.x < left))
    on_left = [label for label in labels if label[2]]
    use_left = len(on_left) >= 3
    chosen = on_left if use_left else [label for label in labels if not label[2]]
    if len(chosen) < 3:
        raise ValueError("fewer than three axis labels")
    column = left - 5 if use_left else right + 5
    ticks = [(a + b) / 2 for a, b in _runs(np.nonzero(_grey(image)[600:1345, column])[0].tolist())]
    points = []
    for value, centre, _ in chosen:
        near = min((t + 600 for t in ticks), key=lambda t: abs(t - centre), default=None)
        points.append((near if near is not None and abs(near - centre) <= 8 else centre, value))
    while True:
        rows = np.array([p[0] for p in points])
        values = np.array([p[1] for p in points])
        slope, intercept = np.polyfit(rows, values, 1)
        residual = np.abs((values - (intercept + slope * rows)) / slope)
        if residual.max() <= 2 or len(points) <= 3:
            return Scale(float(slope), float(intercept), float(residual.max()))
        points.pop(int(residual.argmax()))


def _near(image: Image, colour: tuple[int, int, int], limit: int = 45) -> np.ndarray:
    return np.abs(image.rgb - np.array(colour, np.int16)).sum(axis=2) < limit


@dataclass(frozen=True)
class Edge:
    column: float
    row: float
    top: bool


def line_edges(
    image: Image,
    colour: tuple[int, int, int],
    others: list[tuple[int, int, int]],
    hidden: list[tuple[float, float, float, float]],
) -> list[Edge]:
    """Sub-pixel top and bottom edge of one line colour in every plot column."""
    left, right = plot_edges(image)
    core = _near(image, colour)
    other = np.zeros(core.shape, bool)
    for c in others:
        other |= _near(image, c, 90)
    for x0, y0, x1, y1 in hidden:
        core[int(y0) : int(y1), int(x0) : int(x1)] = False
    channel = colour.index(min(colour))
    ink = colour[channel]
    plane = image.rgb[:, :, channel]
    edges: list[Edge] = []
    previous: float | None = None
    for x in range(right - 14, left, -1):
        found = _runs((np.nonzero(core[600:1340, x])[0] + 600).tolist())
        if not found:
            continue
        if previous is None:
            a, b = max(found, key=lambda r: r[1] - r[0])
        else:
            a, b = min(found, key=lambda r: max(r[0] - previous, previous - r[1], 0))
        previous = (a + b) / 2
        for top, start, step in ((True, a, -1), (False, b, 1)):
            if other[min(start + step, start + 4 * step) : max(start + step, start + 4 * step) + 1, x].any():
                continue
            background = int(plane[start + 4 * step, x])
            if background - ink < 60:
                continue
            cover = sum(
                min(1.0, max(0.0, (background - int(plane[start + k * step, x])) / (background - ink)))
                for k in (1, 2)
            )
            edges.append(Edge(x + 0.5, start - cover if top else start + 1 + cover, top))
    return edges


def end_marker(image: Image, colour: tuple[int, int, int]) -> float | None:
    """Row of the ring drawn on the last point, if any."""
    _, right = plot_edges(image)
    rows = (np.nonzero(_near(image, colour)[600:1340, right])[0] + 600).tolist()
    found = _runs(rows)
    if len(found) >= 2 and 10 < found[-1][1] - found[0][0] < 40:
        return (found[0][0] + found[-1][1] + 1) / 2
    return None


def fit_polyline(
    edges: list[Edge], start: float, end: float, steps: int, last_row: float | None
) -> tuple[np.ndarray, float, float]:
    """Vertex rows of the polyline whose stroke best reproduces the observed edges.

    Returns the rows, the horizontal shift used and the median edge misfit in pixels.
    """
    columns = np.array([e.column for e in edges])
    observed = np.array([e.row for e in edges])
    sign = np.where([e.top for e in edges], -1.0, 1.0)
    thickness: dict[float, dict[bool, float]] = {}
    for e in edges:
        thickness.setdefault(e.column, {})[e.top] = e.row
    widths = [v[False] - v[True] for v in thickness.values() if len(v) == 2]
    radius = float(np.percentile(widths, 10)) / 2
    offsets = np.linspace(-radius, radius, 41)
    lift = np.sqrt(np.maximum(radius**2 - offsets**2, 0.0))
    spacing = (end - start) / steps
    best: tuple[np.ndarray, float, float] | None = None
    for shift in (-2.0, -1.0, 0.0, 1.0, 2.0):
        u = columns[:, None] + offsets[None, :]
        position = np.clip((u - start - shift) / spacing, 0, steps)
        index = np.minimum(position.astype(int), steps - 1)
        fraction = position - index
        vertex_x = start + shift + spacing * np.arange(steps + 1)
        order = np.argsort(columns)
        rows = np.interp(vertex_x, columns[order], observed[order] - sign[order] * radius)
        second = np.diff(np.eye(steps + 1), 2, axis=0) * 0.02
        every = np.arange(len(edges))
        for _ in range(40):
            surface = rows[index] * (1 - fraction) + rows[index + 1] * fraction + sign[:, None] * lift[None, :]
            pick = np.argmax(surface * sign[:, None], axis=1)
            error = surface[every, pick] - observed
            weight = np.minimum(1.0, 0.6 / np.maximum(np.abs(error), 1e-9)) ** 0.5
            jacobian = np.zeros((len(edges), steps + 1))
            i, f = index[every, pick], fraction[every, pick]
            jacobian[every, i] += 1 - f
            jacobian[every, i + 1] += f
            extra = [second]
            target = [-second @ rows]
            if last_row is not None:
                pin = np.zeros((1, steps + 1))
                pin[0, -1] = 3.0
                extra.append(pin)
                target.append(np.array([3.0 * (last_row - rows[-1])]))
            damping = np.eye(steps + 1) * 0.05
            a = np.vstack([jacobian * weight[:, None], *extra, damping])
            b = np.concatenate([-error * weight, *target, np.zeros(steps + 1)])
            change = np.linalg.solve(a.T @ a, a.T @ b)
            rows = rows + change
            if np.abs(change).max() < 0.01:
                break
        misfit = float(np.mean(np.minimum(np.abs(error), 2.0)))
        if best is None or misfit < best[2]:
            best = (rows, shift, misfit)
    assert best is not None
    return best


def _day(text: str) -> dt.date:
    rest = text[3:].replace(",", "").split()
    return dt.date(int(rest[1]), MONTHS[text[:3]], int(rest[0]))


def date_range(items: list[Text]) -> tuple[dt.date, dt.date]:
    for item in items:
        match = re.search(r"([A-Z][a-z]{2} ?\d+, \d{4})\s*[-–]\s*([A-Z][a-z]{2} ?\d+, \d{4})", item.t)
        if match:
            return _day(match.group(1)), _day(match.group(2))
    raise ValueError("date range not found")


def hidden_boxes(image: Image, items: list[Text]) -> list[tuple[float, float, float, float]]:
    """Legend and annotation boxes that cover the line inside the plot."""
    left, right = plot_edges(image)
    return [
        (t.x - 110, t.y - 40, t.x + t.w + 30, t.y + t.h + 40)
        for t in items
        if left < t.x < right and 650 < t.y < 1290 and " - $" in t.t.replace("—", "-").replace("–", "-")
    ]


def trace_daily(path: Path, items: list[Text]) -> tuple[dict[dt.date, float], dict[str, float]]:
    image = Image(path)
    scale = value_scale(image, items)
    first, last = date_range(items)
    left, right = plot_edges(image)
    days = (last - first).days
    edges = line_edges(image, BLUE, [], hidden_boxes(image, items))
    rows, shift, misfit = fit_polyline(edges, left + 0.5, right + 0.5, days, end_marker(image, BLUE))
    seen = {int((e.column - left - shift) / (right - left) * days + 0.5) for e in edges}
    values = {
        first + dt.timedelta(days=n): scale.value(float(rows[n]))
        for n in range(days + 1)
        if any(k in seen for k in range(n - 2, n + 3)) or n >= days - 6
    }
    return values, {"axis_residual_px": scale.residual_px, "shift_px": shift, "misfit_px": misfit}


def trace_curve(path: Path, items: list[Text]) -> dict[str, dict[int, float]]:
    """Value at every whole month 0-36 for each snapshot line."""
    image = Image(path)
    scale = value_scale(image, items)
    left, right = plot_edges(image)
    out: dict[str, dict[int, float]] = {}
    for name, colour in SNAPSHOTS.items():
        others = [c for other, c in SNAPSHOTS.items() if other != name]
        edges = line_edges(image, colour, others, [])
        if len(edges) < 1000:
            log.info("%s: no %s line on this chart", path.stem, name)
            continue
        rows, _, _ = fit_polyline(edges, left + 0.5, right + 0.5, 144, end_marker(image, colour))
        out[name] = {month: scale.value(float(rows[month * 4])) for month in range(37)}
    return out


def printed_checks(items: list[Text], values: dict[dt.date, float]) -> dict[str, tuple[float, float]]:
    """Printed last, high and low of a chart against the traced values on those dates."""
    money = [t for t in items if re.fullmatch(r"\$\d+\.\d+(\s*/\w+)?", t.t.strip())]
    out: dict[str, tuple[float, float]] = {}
    headline = [t for t in money if t.x < 250 and 400 < t.y < 500]
    if headline:
        out["last"] = (float(headline[0].t.split("/")[0].strip(" $")), values[max(values)])
    for label in ("High", "Low"):
        head = next((t for t in items if t.t.strip() == label and t.y < 500), None)
        if head is None:
            continue
        below = [t for t in items if abs(t.x - head.x) < 40 and head.y < t.y < head.y + 160]
        number = next((t for t in below if re.fullmatch(r"\$\d+\.\d+", t.t.strip())), None)
        when = next((t for t in below if re.fullmatch(r"[A-Z][a-z]{2} \d+", t.t.strip())), None)
        if number is None or when is None:
            continue
        pick = max if label == "High" else min
        out[label.lower()] = (float(number.t.strip("$")), pick(values.values()))
    return out


def anchor_printed(items: list[Text], values: dict[dt.date, float]) -> dict[dt.date, float]:
    """Use the printed high and low where the ring drawn on that point hides the line's tip."""
    out = dict(values)
    for label in ("High", "Low"):
        head = next((t for t in items if t.t.strip() == label and t.y < 500), None)
        if head is None:
            continue
        below = [t for t in items if abs(t.x - head.x) < 40 and head.y < t.y < head.y + 160]
        number = next((t for t in below if re.fullmatch(r"\$\d+\.\d+", t.t.strip())), None)
        when = next((t for t in below if re.fullmatch(r"[A-Z][a-z]{2} \d+", t.t.strip())), None)
        if number is None or when is None:
            continue
        month, day = when.t.split()
        printed = float(number.t.strip("$"))
        matching = [d for d in out if (d.month, d.day) == (MONTHS[month], int(day))]
        if not matching:
            continue
        chosen = min(matching, key=lambda d: abs(out[d] - printed))
        if abs(out[chosen] - printed) > 0.005:
            out[chosen] = printed
    return out


def exact_values(series: str, path: Path = Path("private/values/silicondata.csv")) -> dict[dt.date, float]:
    """Previously collected exact values from the publisher's own charts, before December 2026."""
    with path.open(newline="") as handle:
        rows = csv.DictReader(line for line in handle if not line.startswith("#"))
        return {
            dt.date.fromisoformat(r["date"]): float(r["value"])
            for r in rows
            if r["series"] == series
            and r["method_of_reading"].startswith("embedded chart data")
            and r["date"] < HOLDOUT.isoformat()
        }


def error_report(traced: dict[dt.date, float], exact: dict[dt.date, float]) -> str:
    days = sorted(set(traced) & set(exact))
    if len(days) < 3:
        return f"only {len(days)} common days"
    errors = [traced[d] / exact[d] - 1 for d in days]
    rmse = math.sqrt(sum(e * e for e in errors) / len(errors))
    cent = sum(round(traced[d], 2) == round(exact[d], 2) for d in days) / len(days)
    pairs = [(a, b) for a, b in itertools.pairwise(days) if (b - a).days == 1]
    x = [math.log(traced[b] / traced[a]) for a, b in pairs]
    y = [math.log(exact[b] / exact[a]) for a, b in pairs]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    cov = sum((i - mx) * (j - my) for i, j in zip(x, y))
    norm = math.sqrt(sum((i - mx) ** 2 for i in x) * sum((j - my) ** 2 for j in y))
    corr = cov / norm if norm > 0 else float("nan")
    return (
        f"days={len(days)} rmse={rmse:.3%} worst={max(map(abs, errors)):.3%} "
        f"to_the_cent={cent:.0%} daily_change_corr={corr:.3f}"
    )


EXACT = {
    "index_h100_neocloud_all": "SDH100RT",
    "index_a100_neocloud_all": "SDA100RT",
    "index_b200_neocloud_all": "SDB200RT",
}


def _write(name: str, header: list[str], rows: list[list[str]]) -> None:
    with (OUTPUT / f"{name}.csv").open("w", newline="") as handle:
        handle.write("# individual research use; read from chart images, approximate\n")
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    text = read_text()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    report: list[list[str]] = []
    for path in sorted(SOURCE.glob("*.png")):
        name = path.stem
        if name.startswith(("index_", "term_")):
            try:
                values, fit = trace_daily(path, text[path.name])
            except ValueError as error:
                log.error("%s: %s", name, error)
                report.append([name, "failed", str(error), "", ""])
                continue
            _write(
                name,
                ["date", "value", "holdout"],
                [[d.isoformat(), f"{v:.4f}", str(int(d >= HOLDOUT))] for d, v in values.items()],
            )
            traced_only = values
            for label, (printed, traced) in printed_checks(text[path.name], values).items():
                report.append([name, label, f"{printed:.2f}", f"{traced:.4f}", f"{traced / printed - 1:.4%}"])
            values = anchor_printed(text[path.name], values)
            extra = f" | {error_report(traced_only, exact_values(EXACT[name]))}" if name in EXACT else ""
            log.info("%s days=%d %s%s", name, len(values), {k: round(v, 2) for k, v in fit.items()}, extra)
        elif name.startswith(("curve_", "forward_")):
            curves = trace_curve(path, text[path.name])
            _write(
                name,
                ["snapshot", "month", "value"],
                [[s, str(m), f"{v:.4f}"] for s, months in curves.items() for m, v in months.items()],
            )
            log.info("%s month1=%s month36=%s", name, *(
                [round(c[m], 2) for c in curves.values()] for m in (1, 36)))
    _write("checks_printed", ["chart", "point", "printed", "traced", "error"], report)


if __name__ == "__main__":
    main()
