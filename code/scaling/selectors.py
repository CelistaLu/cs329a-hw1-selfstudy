"""Selection rules for repeated-sampling systems."""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Sequence


def majority_vote(labels: Sequence[str]) -> str:
    if not labels:
        raise ValueError("labels must be non-empty")
    totals: dict[str, float] = defaultdict(float)
    first: dict[str, int] = {}
    for i, label in enumerate(labels):
        totals[label] += 1.0
        first.setdefault(label, i)
    return max(totals, key=lambda x: (totals[x], -first[x]))


def weighted_vote(labels: Sequence[str], weights: Sequence[float]) -> str:
    if len(labels) != len(weights) or not labels:
        raise ValueError("labels and weights must have equal non-zero length")
    totals: dict[str, float] = defaultdict(float)
    first: dict[str, int] = {}
    for i, (label, weight) in enumerate(zip(labels, weights)):
        totals[label] += weight
        first.setdefault(label, i)
    return max(totals, key=lambda x: (totals[x], -first[x]))


def best_by_outcome_score(scores: Sequence[float]) -> int:
    if not scores:
        raise ValueError("scores must be non-empty")
    return max(range(len(scores)), key=scores.__getitem__)


def aggregate_process_scores(step_scores: Sequence[float], mode: str = "min") -> float:
    if not step_scores:
        raise ValueError("step_scores must be non-empty")
    if mode == "min":
        return min(step_scores)
    if mode == "product":
        result = 1.0
        for score in step_scores:
            result *= score
        return result
    if mode == "geometric_mean":
        eps = 1e-12
        return math.exp(sum(math.log(max(eps, x)) for x in step_scores) / len(step_scores))
    raise ValueError(f"unknown aggregation mode: {mode}")


def verifier_weight(eta: float) -> float:
    if not 0.5 < eta < 1.0:
        raise ValueError("eta must be in (0.5, 1)")
    return math.log(eta / (1.0 - eta))


def estimate_three_verifier_accuracies(
    c12: float, c13: float, c23: float
) -> tuple[float, float, float]:
    """Estimate eta_i from pair correlations under conditional independence.

    With lambda_i = 2 eta_i - 1, c_ij = E[v_i v_j] = lambda_i lambda_j.
    The positive roots are selected because every verifier is assumed better than chance.
    """
    if min(c12, c13, c23) <= 0:
        raise ValueError("positive pair correlations are required")
    l1 = math.sqrt(c12 * c13 / c23)
    l2 = math.sqrt(c12 * c23 / c13)
    l3 = math.sqrt(c13 * c23 / c12)
    if max(l1, l2, l3) >= 1.0:
        raise ValueError("correlations are inconsistent with the model")
    return tuple((1.0 + x) / 2.0 for x in (l1, l2, l3))

