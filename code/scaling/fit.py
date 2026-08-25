"""Dependency-free curve fitting for the three HW1 scaling models."""

from __future__ import annotations

import math
from typing import Callable, Sequence


def _linear_fit(xs: Sequence[float], ys: Sequence[float]) -> tuple[float, float]:
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("need equally sized sequences with at least two points")
    xbar = sum(xs) / len(xs)
    ybar = sum(ys) / len(ys)
    denom = sum((x - xbar) ** 2 for x in xs)
    slope = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys)) / denom
    return ybar - slope * xbar, slope


def fit_failure_power(k: Sequence[int], coverage: Sequence[float]) -> dict[str, float]:
    # 1-cov = C k^{-b}
    intercept, slope = _linear_fit(
        [math.log(x) for x in k], [math.log(1.0 - y) for y in coverage]
    )
    return {"C": math.exp(intercept), "b": -slope}


def fit_failure_exponential(k: Sequence[int], coverage: Sequence[float]) -> dict[str, float]:
    # 1-cov = C exp(-b k)
    intercept, slope = _linear_fit(list(map(float, k)), [math.log(1.0 - y) for y in coverage])
    return {"C": math.exp(intercept), "b": -slope}


def fit_exponentiated_power(k: Sequence[int], coverage: Sequence[float]) -> dict[str, float]:
    # log(cov) = -a k^{-b}; hence log(-log(cov)) = log(a) - b log(k)
    intercept, slope = _linear_fit(
        [math.log(x) for x in k], [math.log(-math.log(y)) for y in coverage]
    )
    return {"a": math.exp(intercept), "b": -slope}


def predict(model: str, params: dict[str, float], k: float) -> float:
    if model == "power":
        return 1.0 - params["C"] * k ** (-params["b"])
    if model == "exponential":
        return 1.0 - params["C"] * math.exp(-params["b"] * k)
    if model == "exponentiated_power":
        return math.exp(-params["a"] * k ** (-params["b"]))
    raise ValueError(model)

