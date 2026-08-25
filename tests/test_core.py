import math
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from code.scaling.estimators import pass_at_k, plugin_pass_at_k
from code.scaling.prm import hard_prefix_value, soft_prefix_value
from code.scaling.selectors import estimate_three_verifier_accuracies
from code.toy.synthetic import beta_coverage, exact_attack_accuracy, approximate_optimal_n


class CoreTests(unittest.TestCase):
    def test_pass_at_k_edges(self):
        self.assertEqual(pass_at_k(10, 0, 5), 0.0)
        self.assertEqual(pass_at_k(10, 10, 5), 1.0)
        self.assertAlmostEqual(pass_at_k(10, 2, 1), 0.2)

    def test_10k_simulated_samples_under_one_percent(self):
        rng = random.Random(2)
        n, p = 10_000, 0.1
        c = sum(rng.random() < p for _ in range(n))
        for k in range(1, 101):
            truth = 1.0 - (1.0 - p) ** k
            estimate = pass_at_k(n, c, k)
            self.assertLess(abs(estimate - truth) / truth, 0.01)

    def test_math_shepherd_labels(self):
        xs = [False, True, False, True]
        self.assertEqual(soft_prefix_value(xs), 0.5)
        self.assertEqual(hard_prefix_value(xs), 1)

    def test_three_verifier_recovery(self):
        lambdas = [0.2, 0.4, 0.8]
        etas = estimate_three_verifier_accuracies(
            lambdas[0] * lambdas[1], lambdas[0] * lambdas[2], lambdas[1] * lambdas[2]
        )
        self.assertEqual(tuple(round(x, 8) for x in etas), (0.6, 0.7, 0.9))

    def test_beta_coverage(self):
        self.assertAlmostEqual(beta_coverage(1.0, 1.0, 1), 0.5)
        self.assertAlmostEqual(beta_coverage(1.0, 1.0, 9), 0.9)

    def test_attack_optimum_near_45(self):
        nstar = approximate_optimal_n(0.1, 1e-3)
        self.assertTrue(44 < nstar < 47)
        discrete = max(range(1, 101), key=lambda n: exact_attack_accuracy(n, 0.1, 1e-3))
        self.assertTrue(44 <= discrete <= 46)


if __name__ == "__main__":
    unittest.main()

