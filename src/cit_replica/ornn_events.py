"""Venue-only selection followed by a common-date randomization test."""

from datetime import date

import numpy as np

from .ornn_data import Inputs, Series
from .ornn_score import FRESH, START, calendar
from .ornn_vintage import DAY


def events(inputs: Inputs, gpu: str) -> list[tuple[str, date, int]]:
    found = []
    for key, v in inputs.items():
        if gpu == "H100" and "/H100-SXM/" not in key:
            continue
        for d, p in v.items():
            if d - DAY not in v:
                continue
            base = v[d - DAY]
            move = p / base - 1
            sign = 1 if move > 0 else -1
            if abs(move) > 0.30 or (
                abs(move) > 0.10
                and all(
                    d + i * DAY in v and sign * (v[d + i * DAY] / base - 1) > 0.10
                    for i in (1, 2)
                )
            ):
                found.append((key, d, sign))
    return found


def study(found: list[tuple[str, date, int]], target: Series, gpu: str) -> None:
    abnormal = {}
    for d in calendar(START + 10 * DAY, FRESH - 3 * DAY):
        if all(d + i * DAY in target for i in range(-10, 4)):
            # Five-day return less five days of average pre-event drift.
            abnormal[d] = np.log(
                target[d + 3 * DAY] / target[d - 2 * DAY]
            ) - 5 / 7 * np.log(target[d - 3 * DAY] / target[d - 10 * DAY])
    signs = []
    values = []
    for key, d, s in found:
        if d not in abnormal:
            continue
        if gpu == "B200" and date(2026, 5, 9) <= d <= date(2026, 5, 12):
            print("found earlier", key, d, f"{abnormal[d]:.2%}")
            continue
        signs.append(s)
        values.append(abnormal[d])
    print("events", len(found), "usable excluding earlier", len(values))
    if signs:
        null = (
            np.random.default_rng(5).choice(
                list(abnormal.values()), size=(1000, len(signs))
            )
            @ signs
            / len(signs)
        )
        actual = np.mean(np.multiply(values, signs))
        print(
            "directional excess",
            f"{actual:.2%}",
            "random 95%",
            np.percentile(null, 95),
            "p",
            (1 + sum(null >= actual)) / 1001,
        )
