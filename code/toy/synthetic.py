"""Synthetic problem-difficulty and verifier models from HW1."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class SyntheticConfig:
    alpha: float = 0.7
    beta: float = 4.0
    mu_correct: float = 1.0
    mu_wrong: float = 0.0
    sigma: float = 1.0
    attack_q: float = 0.0


def beta_coverage(alpha: float, beta: float, k: int) -> float:
    log_failure = (
        math.lgamma(alpha + beta) + math.lgamma(beta + k)
        - math.lgamma(beta) - math.lgamma(alpha + beta + k)
    )
    return 1.0 - math.exp(log_failure)


def simulate_problem(rng: random.Random, n: int, cfg: SyntheticConfig):
    p = rng.betavariate(cfg.alpha, cfg.beta)
    correct, scores = [], []
    for _ in range(n):
        y = rng.random() < p
        attacked = (not y) and rng.random() < cfg.attack_q
        score = rng.gauss(cfg.mu_correct if y else cfg.mu_wrong, cfg.sigma)
        if attacked:
            score = float("inf")
        correct.append(y)
        scores.append(score)
    return p, correct, scores


def approximate_attack_accuracy(n: float, p: float, q: float) -> float:
    return (1.0 - (1.0 - p) ** n) * (1.0 - q) ** ((1.0 - p) * n)


def exact_attack_accuracy(n: int, p: float, q: float) -> float:
    # P(no attacked wrong) - P(no attacked wrong and no correct)
    return (1.0 - (1.0 - p) * q) ** n - ((1.0 - p) * (1.0 - q)) ** n


def approximate_optimal_n(p: float, q: float) -> float:
    if not (0 < p < 1 and 0 < q < 1):
        raise ValueError("p and q must lie in (0, 1)")
    r = 1.0 - p
    lp = math.log(1.0 / r)
    lq = math.log(1.0 / (1.0 - q))
    a = r * lq / lp
    u = a / (1.0 + a)
    return math.log(u) / math.log(r)

