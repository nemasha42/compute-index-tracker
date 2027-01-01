"""E17: do list prices as they stood before publication time follow the indexes better?

The stored SkyPilot rows are the last catalogue commit of each UTC day, so they can hold
changes made after an index was published. Here the SkyPilot rows are rebuilt from the
catalogue history at a cut-off time; every other source stays as stored (its time of day
is unknown). The "end" cut-off is a control and must reproduce the stored rows.
Development dates only.
"""

import logging
import subprocess
from bisect import bisect_right
from collections.abc import Callable
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import numpy as np

from cit_inputs.model import Row, aggregate, provider_name
from cit_inputs.net import GitRepo
from cit_inputs.sources.skypilot import REPO, Quote, latest_files, parse
from cit_replica import rules, sd_data
from cit_replica.ceiling import (
    FIRST,
    LAST,
    VALUES,
    Daily,
    desk_target,
    publication_pairs,
)

LOG = logging.getLogger(__name__)
FAMILIES = {"H100": ["SDH100RT", "DESKH100"], "A100": ["SDA100RT"],
            "H200": ["DESKH200"], "B200": ["SDB200RT", "DESKB200"]}
CUTOFFS: dict[str, Callable[[date], datetime]] = {
    "end of day": lambda day: datetime.combine(day, time(23, 59, 59), UTC),
    "19:00 UTC": lambda day: datetime.combine(day, time(19), UTC),
    "16:30 NY": lambda day: datetime.combine(day, time(16, 30), ZoneInfo("America/New_York")),
}


class History:
    def __init__(self) -> None:
        self.repo = GitRepo(REPO, sd_data.PRICES.parent / "skypilot" / "repo")
        command = ["git", "-C", str(self.repo.path), "log", "origin/HEAD", "--format=%ct %H",
                   "--", "catalogs"]
        out = subprocess.run(command, capture_output=True, text=True, check=True).stdout
        commits = []
        for line in out.splitlines():
            stamp, commit = line.split()
            commits.append((int(stamp), commit))
        self.commits = sorted(commits)
        self.stamps = [stamp for stamp, _ in self.commits]
        self.parsed: dict[str, list[Quote]] = {}
        self.days: dict[str, list[Row]] = {}

    def rows(self, day: date, cutoff: Callable[[date], datetime]) -> list[Row]:
        """SkyPilot rows of the last commit at or before the cut-off, if made that day."""
        moment = cutoff(day)
        found = bisect_right(self.stamps, moment.timestamp()) - 1
        if found < 0 or moment.timestamp() - self.stamps[found] >= 86400:
            return []
        commit = self.commits[found][1]
        if commit not in self.days:
            rows: list[Row] = []
            for provider, blob in latest_files(self.repo.files(commit, "catalogs")).items():
                if blob not in self.parsed:
                    self.parsed[blob] = parse(self.repo.show(blob))
                rows += [Row("", provider_name(provider), model, count, region, term, price, "",
                             "skypilot", "") for model, count, region, term, price
                         in self.parsed[blob]]
            self.days[commit] = aggregate(rows, "min")
        return self.days[commit]


def rebuilt(history: History, gpu: str, wide: bool,
            cutoff: Callable[[date], datetime]) -> list[sd_data.Record]:
    """rules.records with the SkyPilot part replaced by the state at the cut-off."""
    sources = sd_data.PANEL_SOURCE | {"digitalocean": "skypilot"}
    kept = [r for r in rules.records(gpu, wide) if not (
        r.provider.startswith("skypilot/") if wide else sources[r.provider] == "skypilot")]
    day = FIRST - timedelta(rules.CARRY)
    while day <= LAST:
        for row in history.rows(day, cutoff):
            if not (row.gpu_model.startswith(gpu) and row.term == "on_demand"
                    and 0.05 < row.usd_per_gpu_hour < 100):
                continue
            if wide:
                name = f"skypilot/{row.provider}"
            elif sources.get(row.provider) == "skypilot":
                name = row.provider
            else:
                continue
            kept.append(sd_data.Record(day, name, row.gpu_model, row.usd_per_gpu_hour))
        day += timedelta(1)
    return kept


def score(name: str, target: Daily, providers: dict[str, rules.Daily]) -> tuple[float, float, int]:
    """(equal weights, weights picked in hindsight) change correlation, same day."""
    days = sorted({d for p in publication_pairs(target) for d in p})
    values, present = rules.panel_matrix(providers, days)
    usable = present.sum(axis=1) >= rules.MIN_PROVIDERS
    position = {d: i for i, d in enumerate(days)}
    pairs = [(position[p], position[d]) for p, d in publication_pairs(target)
             if usable[position[p]] and usable[position[d]]]
    if len(pairs) < 30:
        LOG.warning("%s: only %s usable changes", name, len(pairs))
        return float("nan"), float("nan"), len(pairs)
    kept = np.flatnonzero(present.any(axis=0))
    values, present = values[:, kept], present[:, kept]
    values[~usable], present[~usable] = 1.0, 1.0  # no scored step touches these rows
    steps = (np.array([a for a, _ in pairs]), np.array([b for _, b in pairs]))
    y = rules.step_changes(np.array([target.get(d, 1.0) for d in days]), steps)
    equal = np.full(len(kept), 1 / len(kept))
    best = rules.best_weights(values, present, steps, y, np.random.default_rng(0))
    return (rules.correlation(equal, values, present, steps, y),
            rules.correlation(best, values, present, steps, y), len(pairs))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    history = History()
    for gpu, names in FAMILIES.items():
        for wide in (False, True):
            stored = list(rules.records(gpu, wide))
            variants = {"stored": stored} | {
                label: rebuilt(history, gpu, wide, cutoff) for label, cutoff in CUTOFFS.items()}
            as_set = {label: {(r.day, r.provider, r.model, round(r.price, 4)) for r in rows}
                      for label, rows in variants.items()}
            for label, rows in variants.items():
                providers = rules.figures(rows, "mean")
                for name in names:
                    target = (desk_target(name) if name.startswith("DESK")
                              else sd_data.published(name, (FIRST, LAST), VALUES))
                    equal, best, count = score(name, target, providers)
                    LOG.info("%s %s %-10s: equal %+.3f, hindsight %+.3f, %s changes, "
                             "rows differing from stored %s", name, "wide" if wide else "panel",
                             label, equal, best, count, len(as_set[label] ^ as_set["stored"]))


if __name__ == "__main__":
    main()
