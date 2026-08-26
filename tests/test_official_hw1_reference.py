import unittest

from official_hw1.reference_solution import (
    SelfImprovementWorkflow,
    create_aggregation_prompts,
    deterministic_majority,
    llm_vote,
    majority_answer,
    quantitative_summary,
    zero_shot_correctness,
)


class FakeSampler:
    def __init__(self, mapping):
        self.mapping = mapping

    def __call__(self, prompts):
        if isinstance(prompts, str):
            return [[self.mapping[prompts]]]
        return [[self.mapping[prompt]] for prompt in prompts]


class FakeVerifier:
    def verify(self, prediction, answer):
        return int(prediction.endswith(answer))


class OfficialHW1ReferenceTests(unittest.TestCase):
    def test_zero_shot_shape_and_scoring(self):
        problems = [
            {"problem": "p1", "answer": "7"},
            {"problem": "p2", "answer": "9"},
        ]
        sampler = FakeSampler({"p1": "Final Answer: 7", "p2": "Final Answer: 8"})
        self.assertEqual(zero_shot_correctness(sampler, problems, FakeVerifier()), [1, 0])

    def test_majority_tie_break_is_deterministic(self):
        self.assertEqual(deterministic_majority(["b", "a", "a", "b"]), "b")

    def test_majority_normalizes_before_counting(self):
        parse = lambda value: value.split(":")[-1].strip()
        self.assertEqual(majority_answer(["x: 4", "answer:4", "x: 5"], parse), "4")

    def test_aggregation_prompt_contains_every_candidate(self):
        prompt = create_aggregation_prompts(["P"], [["S1", "S2"]])[0]
        self.assertIn("Solution 1:\nS1", prompt)
        self.assertIn("Solution 2:\nS2", prompt)

    def test_llm_vote_flattens_judge_response(self):
        sampler = lambda prompts: [["candidate A", "candidate B"] for _ in prompts]
        aggregator = lambda prompts: [["Final Answer: 42"] for _ in prompts]
        result = llm_vote(sampler, aggregator, ["problem"])
        self.assertEqual(result[0][0], "Final Answer: 42")
        self.assertEqual(result[0][1], ["candidate A", "candidate B"])

    def test_self_improvement_workflow(self):
        generator = FakeSampler({"P": "Final Answer: 1"})
        critic = lambda prompt: [["The final calculation is wrong."]]
        regenerator = lambda prompt: [["Final Answer: 2"]]
        workflow = SelfImprovementWorkflow(generator, critic, regenerator, FakeVerifier())
        result = workflow.improve_solution("P")
        evaluation = workflow.evaluate(result, "2")
        self.assertTrue(evaluation["improvement"])
        self.assertFalse(evaluation["regression"])

    def test_quantitative_summary_costs(self):
        summary = quantitative_summary(
            0.20, [1, 2, 4, 8, 16], [0.20, 0.25, 0.30, 0.32, 0.33],
            0.36, 0.20, 0.30,
        )
        self.assertAlmostEqual(summary["majority_gain_per_additional_call"], 0.13 / 15)
        self.assertAlmostEqual(summary["self_improvement_gain_per_additional_call"], 0.05)
        self.assertEqual(summary["api_calls_per_problem"]["llm_voting_n16"], 17)


if __name__ == "__main__":
    unittest.main()
