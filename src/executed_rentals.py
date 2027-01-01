"""Collect Akash leases and Clore rented offers and write private/values/rentals.csv."""

import bisect
import csv
import json
import logging
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "private" / "raw"
AKASH = RAW / "akash_leases"
LCD = "https://akash-api.polkachu.com"
START = datetime(2026, 8, 1, tzinfo=UTC)
MODELS = ("h100", "h200", "b200", "b300")
PAUSE_SECONDS = 0.35
LOG = logging.getLogger("executed_rentals")


def get(path: str) -> Any:
    """GET one LCD path, retrying transient errors."""
    request = urllib.request.Request(LCD + path, headers={"User-Agent": "research-client/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                time.sleep(PAUSE_SECONDS)
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 529) or attempt == 2:
                raise
            LOG.warning("HTTP %s, retrying %s", error.code, path)
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt == 2:
                raise
            LOG.warning("%s, retrying %s", error, path)
        time.sleep(2**attempt)
    raise RuntimeError(f"unreachable: {path}")


def cached(name: str, fetch: Any) -> Any:
    path = AKASH / name
    if path.exists():
        return json.loads(path.read_text())
    value = fetch()
    path.write_text(json.dumps(value))
    return value


def provider_models() -> dict[str, set[tuple[str, str]]]:
    """Providers that report a target GPU, with every (model, interface) they report."""
    providers = json.loads(max(AKASH.glob("providers_*.json")).read_text())
    result: dict[str, set[tuple[str, str]]] = {}
    for provider in providers:
        models = {(g["model"].lower(), g.get("interface") or "") for g in provider.get("gpuModels", [])}
        if any(m.startswith(MODELS) for m, _ in models):
            result[provider["owner"]] = models
    return result


def leases_of(provider: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    key = None
    while True:
        query = {"pagination.limit": "1000", "filters.provider": provider}
        if key:
            query["pagination.key"] = key
        page = get("/akash/market/v1beta5/leases/list?" + urllib.parse.urlencode(query))
        rows += [item["lease"] for item in page["leases"]]
        key = page["pagination"].get("next_key")
        if not key:
            return rows


def block_time(height: int) -> float:
    header = get(f"/cosmos/base/tendermint/v1beta1/blocks/{height}")["block"]["header"]
    return datetime.fromisoformat(header["time"][:19]).replace(tzinfo=UTC).timestamp()


class Clock:
    """Block height to time, interpolated between sampled block headers."""

    def __init__(self) -> None:
        def fetch() -> list[list[float]]:
            latest = int(get("/cosmos/base/tendermint/v1beta1/blocks/latest")["block"]["header"]["height"])
            # Public nodes keep headers back to about 28.45M; earlier times are extrapolated.
            heights = [h for h in (latest - step * 100_000 for step in range(27)) if h >= 28_500_000]
            return sorted([h, block_time(h)] for h in heights)

        points = cached("block_times.json", fetch)
        self.heights = [p[0] for p in points]
        self.times = [p[1] for p in points]

    def when(self, height: int) -> float:
        i = min(max(bisect.bisect_left(self.heights, height), 1), len(self.heights) - 1)
        h0, h1, t0, t1 = self.heights[i - 1], self.heights[i], self.times[i - 1], self.times[i]
        return t0 + (height - h0) * (t1 - t0) / (h1 - h0)

    def seconds_per_block(self, height: int) -> float:
        return self.when(height + 1) - self.when(height)


def order_of(lease_id: dict[str, Any]) -> dict[str, Any]:
    query = urllib.parse.urlencode({f"id.{k}": lease_id[k] for k in ("owner", "dseq", "gseq", "oseq")})
    return get("/akash/market/v1beta5/orders/info?" + query)["order"]


def gpu_of(order: dict[str, Any], provider: set[tuple[str, str]]) -> tuple[str, int, bool] | None:
    """(gpu label, gpu count, is_trial), or None when the order asks for no target GPU."""
    spec = order["spec"]
    trial = any(a["key"] == "console/trials" for a in spec["requirements"]["attributes"])
    count = 0
    asked: set[str] = set()
    for item in spec["resources"]:
        gpu = item["resource"].get("gpu") or {}
        units = int((gpu.get("units") or {}).get("val") or 0)
        if not units:
            continue
        count += units * int(item["count"])
        for attribute in gpu.get("attributes") or []:
            found = re.match(r"vendor/nvidia/model/([^/*]+)(.*)", attribute["key"])
            if found:
                interface = re.search(r"interface/(\w+)", found.group(2))
                asked.add(found.group(1) + ("|" + interface.group(1) if interface else ""))
    if not count:
        return None
    names = {a.split("|")[0] for a in asked} or {m for m, _ in provider}
    if len(names) != 1:
        return None
    model = names.pop()
    if not model.startswith(MODELS):
        return None
    interfaces = {a.split("|")[1].lower() for a in asked if "|" in a} or {
        i.lower() for m, i in provider if m == model
    }
    kind = interfaces.pop() if len(interfaces) == 1 else "unknown"
    kind = "sxm" if kind.startswith("sxm") else kind
    return f"{model.upper()} {kind.upper()}", count, trial


def akt_prices() -> dict[str, float]:
    data = json.loads((RAW / "coingecko" / "akt_usd_daily.json").read_text())
    return {datetime.fromtimestamp(ms / 1000, UTC).date().isoformat(): p for ms, p in data["prices"]}


def akash_rows() -> list[dict[str, Any]]:
    clock = Clock()
    akt = akt_prices()
    providers = provider_models()
    rows: list[dict[str, Any]] = []
    orders_path = AKASH / "orders.json"
    orders: dict[str, Any] = json.loads(orders_path.read_text()) if orders_path.exists() else {}
    for number, (provider, models) in enumerate(providers.items(), 1):
        leases = cached(f"leases_{provider}.json", lambda owner=provider: leases_of(owner))
        recent = [
            x for x in leases
            if x["state"] == "active" or clock.when(int(x["closed_on"])) >= START.timestamp()
        ]
        LOG.info("provider %s/%s: %s leases, %s since start", number, len(providers), len(leases), len(recent))
        for lease in recent:
            created = int(lease["created_at"])
            opened = clock.when(created)
            if opened < START.timestamp():
                continue
            key = "/".join(str(lease["id"][k]) for k in ("owner", "dseq", "gseq", "oseq"))
            if key not in orders:
                orders[key] = order_of(lease["id"])
                if len(orders) % 200 == 0:
                    orders_path.write_text(json.dumps(orders))
                    LOG.info("%s orders", len(orders))
            found = gpu_of(orders[key], models)
            if found is None:
                continue
            gpu, count, trial = found
            day = datetime.fromtimestamp(opened, UTC).date().isoformat()
            denom = lease["price"]["denom"]
            if denom == "uakt":
                if day not in akt:
                    LOG.warning("no AKT price for %s, lease skipped", day)
                    continue
                unit_usd = akt[day]
            else:
                unit_usd = 1.0  # uact and the USDC ibc denom are dollar units
            per_hour = float(lease["price"]["amount"]) / 1e6 * unit_usd * 3600 / clock.seconds_per_block(created)
            end = clock.when(int(lease["closed_on"])) if lease["state"] != "active" else time.time()
            rows.append({
                "day": day, "source": "akash_trial" if trial else "akash", "gpu": gpu,
                "usd_per_gpu_hour": round(per_hour / count, 4), "gpu_count": count,
                "quantity_basis": f"gpus_in_lease;hours_open={(end - opened) / 3600:.2f}",
                "method": "onchain_lease_rate_incl_cpu_ram;" + ("akt_daily_close" if denom == "uakt" else "usd_denom"),
            })
    orders_path.write_text(json.dumps(orders))
    return rows


def clore_rows() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in sorted((RAW / "clore_snapshots").glob("marketplace_*.json")):
        day = path.stem.split("_")[1][:10]
        for server in json.loads(path.read_text())["servers"]:
            found = re.match(r"(\d+)x NVIDIA (.*(?:H100|H200|B200|B300).*)", server["specs"]["gpu"])
            price = server["price"].get("usd", {}).get("on_demand_usd")
            if not (server["rented"] and found and price):
                continue
            count = int(found.group(1))
            rows.append({
                "day": day, "source": "clore", "gpu": found.group(2),
                "usd_per_gpu_hour": round(float(price) / 24 / count, 4), "gpu_count": count,
                "quantity_basis": "gpus_in_rented_server_at_snapshot",
                "method": "current_ask_of_rented_server_usd_per_day_div24;not_agreed_price",
            })
    return rows


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout)
    rows = sorted(akash_rows() + clore_rows(), key=lambda r: (r["day"], r["source"], r["gpu"]))
    with (ROOT / "private" / "values" / "rentals.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    LOG.info("%s rows", len(rows))


if __name__ == "__main__":
    main()
