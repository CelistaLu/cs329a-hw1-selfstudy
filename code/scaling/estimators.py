"""Numerically stable estimators used in HW1."""

from __future__ import annotations

import math
import random
from collections import Counter
from typing import Iterable, Sequence


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased pass@k estimate from n samples with c successes.

    Computes 1 - C(n-c, k) / C(n, k) without constructing huge integers.
    """
    if not (0 <= c <= n and 1 <= k <= n):
        raise ValueError("require 0 <= c <= n and 1 <= k <= n")
    if n - c < k:
        return 1.0
    failure = 1.0
    for j in range(k):
        failure *= (n - c - j) / (n - j)
    return 1.0 - failure


def plugin_pass_at_k(n: int, c: int, k: int) -> float:
    """Biased plug-in estimator included for comparison."""
    return 1.0 - (1.0 - c / n) ** k


def coverage_from_counts(counts: Sequence[int], n: int, k: int) -> float:
    if not counts:
        raise ValueError("counts must be non-empty")
    return sum(pass_at_k(n, c, k) for c in counts) / len(counts)


def bootstrap_coverage_ci(
    counts: Sequence[int], n: int, k: int, *, reps: int = 2000,
    confidence: float = 0.95, seed: int = 0,
) -> tuple[float, float]:
    """Problem-level percentile bootstrap interval."""
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must be in (0, 1)")
    rng = random.Random(seed)
    m = len(counts)
    values = []
    for _ in range(reps):
        sample = [counts[rng.randrange(m)] for _ in range(m)]
        values.append(coverage_from_counts(sample, n, k))
    values.sort()
    tail = (1.0 - confidence) / 2.0
    lo = values[max(0, int(tail * reps))]
    hi = values[min(reps - 1, int((1.0 - tail) * reps) - 1)]
    return lo, hi


def majority_answer(answers: Sequence[str]) -> str:
    """Deterministic majority vote; earliest appearance breaks ties."""
    if not answers:
        raise ValueError("answers must be non-empty")
    counts = Counter(answers)
    best = max(counts.values())
    return next(a for a in answers if counts[a] == best)


def majority_accuracy(
    answer_sets: Sequence[Sequence[str]], gold: Sequence[str], k: int
) -> float:
    correct = 0
    for answers, target in zip(answer_sets, gold):
        correct += majority_answer(answers[:k]) == target
    return correct / len(gold)


def best_of_n_accuracy(
    correctness: Sequence[Sequence[bool]], scores: Sequence[Sequence[float]], k: int
) -> float:
    correct = 0
    for ys, ss in zip(correctness, scores):
        idx = max(range(min(k, len(ss))), key=lambda i: ss[i])
        correct += bool(ys[idx])
    return correct / len(correctness)

