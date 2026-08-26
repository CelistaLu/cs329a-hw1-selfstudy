"""API-independent reference logic for the official CS329A Fall 2025 HW1.

The official notebook supplies the model clients and AIME25 verifier.  This
module isolates the TODO logic so it can be tested without paid API calls.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Callable, Sequence


def zero_shot_correctness(method, problems: Sequence[dict], verifier) -> list[int]:
    """Evaluate one generated response per problem."""
    prompts = [problem["problem"] for problem in problems]
    response_groups = method(prompts)
    if len(response_groups) != len(problems):
        raise ValueError("sampler returned the wrong number of response groups")
    return [
        int(verifier.verify(group[0], problem["answer"]))
        for group, problem in zip(response_groups, problems)
    ]


def deterministic_majority(items: Sequence[str]) -> str:
    """Return the most common item, breaking ties by earliest appearance."""
    if not items:
        raise ValueError("majority vote requires at least one item")
    counts = Counter(items)
    best = max(counts.values())
    return next(item for item in items if counts[item] == best)


def majority_answer(responses: Sequence[str], parse_answer: Callable[[str], str]) -> str:
    """Normalize final answers and return their deterministic majority."""
    return deterministic_majority([parse_answer(response) for response in responses])


def create_aggregation_prompts(
    problems: Sequence[str], all_responses: Sequence[Sequence[str]]
) -> list[str]:
    if len(problems) != len(all_responses):
        raise ValueError("problems and response groups must have equal length")
    prompts = []
    for problem, responses in zip(problems, all_responses):
        rendered = "\n\n".join(
            f"Solution {index + 1}:\n{response}"
            for index, response in enumerate(responses)
        )
        prompts.append(
            "Here is a math problem:\n"
            f"{problem}\n\n"
            "I have received multiple solutions. Here they are:\n\n"
            f"{rendered}\n\n"
            "Compare the reasoning, recompute disputed steps, and return the "
            "most likely correct solution. End with `Final Answer: ...`."
        )
    return prompts


def llm_vote(sampler, aggregator, prompts: Sequence[str]) -> list[list[object]]:
    """Generate N candidates, ask one judge call per problem, and keep the cache.

    The return shape matches the official notebook: each row contains the judge
    response at index 0 and the full candidate list at index 1.
    """
    all_responses = sampler(list(prompts))
    aggregation_prompts = create_aggregation_prompts(prompts, all_responses)
    judge_groups = aggregator(aggregation_prompts)
    if len(judge_groups) != len(prompts):
        raise ValueError("aggregator returned the wrong number of response groups")
    return [[group[0], candidates] for group, candidates in zip(judge_groups, all_responses)]


def critique_prompt(problem: str, solution: str) -> str:
    return (
        "Problem:\n"
        f"{problem}\n\n"
        "Proposed solution:\n"
        f"{solution}\n\n"
        "Check every mathematical step. Identify logical, calculation, conceptual, "
        "or completeness errors. Give specific corrections, but do not assume the "
        "proposed final answer is correct."
    )


def regeneration_prompt(problem: str, solution: str, feedback: str) -> str:
    return (
        "Problem:\n"
        f"{problem}\n\n"
        "Previous solution:\n"
        f"{solution}\n\n"
        "Critique:\n"
        f"{feedback}\n\n"
        "Produce a corrected solution from scratch. Verify the final result and end "
        "with `Final Answer: ...`."
    )


@dataclass
class SelfImprovementResult:
    problem: str
    original_solution: str
    feedback: str
    improved_solution: str


class SelfImprovementWorkflow:
    """Testable implementation of generation -> critique -> regeneration."""

    def __init__(self, generator, critic, regenerator, verifier):
        self.generator = generator
        self.critic = critic
        self.regenerator = regenerator
        self.verifier = verifier

    @staticmethod
    def _one(sampler, prompt: str) -> str:
        groups = sampler(prompt)
        if not groups or not groups[0]:
            raise ValueError("sampler returned no response")
        return groups[0][0]

    def improve_solution(self, problem: str) -> SelfImprovementResult:
        original = self._one(self.generator, problem)
        feedback = self._one(self.critic, critique_prompt(problem, original))
        improved = self._one(
            self.regenerator, regeneration_prompt(problem, original, feedback)
        )
        return SelfImprovementResult(problem, original, feedback, improved)

    def evaluate(self, result: SelfImprovementResult, answer: str) -> dict[str, object]:
        original_correct = bool(self.verifier.verify(result.original_solution, answer))
        improved_correct = bool(self.verifier.verify(result.improved_solution, answer))
        return {
            "original_correct": original_correct,
            "improved_correct": improved_correct,
            "improvement": improved_correct and not original_correct,
            "regression": original_correct and not improved_correct,
            "correct_answer": answer,
        }


def quantitative_summary(
    zero_shot_accuracy: float,
    majority_levels: Sequence[int],
    majority_accuracies: Sequence[float],
    llm_voting_accuracy: float,
    original_accuracy: float,
    improved_accuracy: float,
) -> dict[str, object]:
    """Compute all numeric comparisons requested in the analysis section."""
    if len(majority_levels) != len(majority_accuracies) or not majority_levels:
        raise ValueError("majority levels and accuracies must have equal non-zero length")
    by_level = dict(zip(majority_levels, majority_accuracies))
    if 1 not in by_level or 16 not in by_level:
        raise ValueError("majority results must include n=1 and n=16")
    gains = [
        majority_accuracies[i] - majority_accuracies[i - 1]
        for i in range(1, len(majority_accuracies))
    ]
    smallest_gain_index = min(range(len(gains)), key=gains.__getitem__) + 1
    methods = {
        "zero_shot": zero_shot_accuracy,
        "majority_n16": by_level[16],
        "llm_voting_n16": llm_voting_accuracy,
        "self_improved": improved_accuracy,
    }
    return {
        "ranking": sorted(methods.items(), key=lambda item: item[1], reverse=True),
        "majority_gain_per_additional_call": (by_level[16] - by_level[1]) / 15,
        "self_improvement_gain_per_additional_call": (
            improved_accuracy - original_accuracy
        ) / 2,
        "self_improvement_absolute_gain": improved_accuracy - original_accuracy,
        "majority_max_accuracy": max(majority_accuracies),
        "diminishing_return_level": majority_levels[smallest_gain_index],
        "llm_vs_majority_n16": llm_voting_accuracy - by_level[16],
        "api_calls_per_problem": {
            "zero_shot": 1,
            "majority_n16": 16,
            "llm_voting_n16": 17,
            "self_improvement": 3,
        },
    }

