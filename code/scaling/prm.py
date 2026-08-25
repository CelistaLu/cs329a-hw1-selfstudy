"""Math-Shepherd-style automatic prefix labels."""

from __future__ import annotations

from typing import Iterable, Sequence


def soft_prefix_value(completion_correctness: Sequence[bool]) -> float:
    if not completion_correctness:
        raise ValueError("at least one rollout is required")
    return sum(bool(x) for x in completion_correctness) / len(completion_correctness)


def hard_prefix_value(completion_correctness: Sequence[bool]) -> int:
    if not completion_correctness:
        raise ValueError("at least one rollout is required")
    return int(any(completion_correctness))


def label_trajectory(rollouts_by_prefix: Sequence[Sequence[bool]]) -> dict[str, list[float]]:
    return {
        "soft": [soft_prefix_value(xs) for xs in rollouts_by_prefix],
        "hard": [float(hard_prefix_value(xs)) for xs in rollouts_by_prefix],
    }

