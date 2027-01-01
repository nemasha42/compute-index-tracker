"""Fetch the public 500.farm Vast.ai history: hourly rented and free prices and GPU counts.

The dashboards at https://500.farm/vastai/charts.v2/ are anonymous; this asks the same
data source for hourly series. Output stays in private/ (individual research use).
"""

import json
import logging
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

LOG = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[2]
STORE = ROOT / "private" / "raw" / "vast_500farm" / "history"
BASE = ("https://500.farm/vastai/grafana.v2/api/datasources/uid/EdgV2xcnz/resources"
        "/api/v1/query_range")
MODELS = ("H100 SXM", "B200", "H200", "H100 NVL", "H100 PCIE", "A100 SXM4", "A100 PCIE")
METRICS = {
    "median": "vastai_ondemand_price_median_dollars",
    "p10": "vastai_ondemand_price_10th_percentile_dollars",
    "p90": "vastai_ondemand_price_90th_percentile_dollars",
    "count": "vastai_gpu_count",
}
VARIANTS = (
    ("vastai_", ("rented", "verified"), ""),
    ("vastai_v2_", ("datacenter", "gpu_count_range", "rented", "verified"), "v2_"),
)
START = datetime(2025, 12, 1, tzinfo=UTC)
STEP = 3600
PAUSE = 2.0
ATTEMPTS = 3
TRANSIENT = (429, 500, 502, 503, 529)


def fetch(query: str, start: int, end: int) -> list[dict]:
    """One range query, retried on transient errors."""
    url = BASE + "?" + urllib.parse.urlencode(
        {"query": query, "start": start, "end": end, "step": STEP})
    request = urllib.request.Request(url, headers={"User-Agent": "research-client"})
    for attempt in range(ATTEMPTS):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                payload = json.load(response)
            break
        except urllib.error.HTTPError as error:
            if error.code not in TRANSIENT or attempt == ATTEMPTS - 1:
                raise
            LOG.warning("HTTP %s, retrying", error.code)
            time.sleep(2 ** attempt)
    if payload.get("status") != "success":
        raise ValueError(f"query failed: {str(payload)[:200]}")
    return payload["data"]["result"]


def merge(results: list[dict],
          labelled: tuple[str, ...] = ("rented", "verified")) -> dict[str, dict[int, float]]:
    """Key series by the given labels; the exporter instance changed, so join them."""
    out: dict[str, dict[int, float]] = {}
    for result in results:
        labels = result["metric"]
        key = "/".join(f"{label}={labels.get(label, '?')}" for label in labelled)
        points = out.setdefault(key, {})
        for stamp, text in result["values"]:
            try:
                value = float(text)
            except ValueError:
                LOG.warning("unreadable value in %s", key)
                continue
            if not math.isnan(value):
                points[int(stamp)] = value
    return out


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    STORE.mkdir(parents=True, exist_ok=True)
    start, end = int(START.timestamp()), int(time.time()) // STEP * STEP
    for model in sys.argv[1:] or MODELS:
        for name, metric in METRICS.items():
            for prefix, labelled, label in VARIANTS:
                query = f'avg_over_time({metric.replace("vastai_", prefix)}{{gpu_name="{model}"}}[1h])'
                save(model, label + name, query, merge(fetch(query, start, end), labelled), end)
                time.sleep(PAUSE)


def save(model: str, name: str, query: str, series: dict, end: int) -> None:
    path = STORE / f"{model.replace(' ', '_')}_{name}.json"
    path.write_text(json.dumps({"query": query, "retrieved_utc": end, "series": series}))
    LOG.info("%s %s: %s series, %s points", model, name, len(series),
             sum(len(points) for points in series.values()))


if __name__ == "__main__":
    main()
