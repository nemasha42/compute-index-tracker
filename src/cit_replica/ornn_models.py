"""Frozen venue combinations."""

import numpy as np
from scipy.optimize import nnls

from .ornn_data import Inputs, Published
from .ornn_vintage import Array


def independent(inputs: Inputs) -> None:
    if any(
        isinstance(v, Published) or "ornn" in k.lower() or "ocpi" in k.lower()
        for k, v in inputs.items()
    ):
        raise ValueError("published input")


def fit(x: Array, y: Array, model: str) -> Array:
    if model == "constant":
        return np.r_[np.zeros(x.shape[1] - 1), y.mean()]
    if model.startswith("centered"):
        z = x[:, :-1]
        w = fit(z - z.mean(0), y - y.mean(), model.replace("centered", "ridge"))
        return np.r_[w, y.mean() - z.mean(0) @ w]
    if model == "equal":
        return (
            np.r_[np.full(x.shape[1] - 1, 1 / (x.shape[1] - 1)), 0.0]
            if np.all(x[:, -1] == 1) and x.shape[1] > 1
            else np.full(x.shape[1], 1 / x.shape[1])
        )
    if model.startswith("single"):
        j = int(model.split()[1])
        w = np.zeros(x.shape[1])
        w[j] = x[:, j] @ y / (x[:, j] @ x[:, j])
        return w
    if model == "nnls":
        return np.asarray(nnls(x, y)[0], dtype=float)
    return np.linalg.solve(
        x.T @ x + float(model.split()[1]) * np.eye(x.shape[1]), x.T @ y
    )


def constant(y: Array) -> float:
    return float(y.mean())
