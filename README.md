# Stanford CS329A | Self-Improving AI Agents

My study notes, assignment solutions, and presentation materials for Stanford CS329A.

## Study guide

| Topic | Where to start |
| --- | --- |
| Lectures 1–3 · Course overview, test-time compute, and verification | [Lecture notes](lecture-notes.md) |
| Lectures 4–6 · Tool feedback, planning, and RL at training time | [Reading notes and worked examples](docs/lectures-04-06.md) |
| Stanford Fall 2025 HW2 · Code generation and verification | [HumanEval solutions and reproduction guide](official_hw2/README.md) |
| Stanford Fall 2025 HW3 · Tool-augmented agents and deep research | [API workflow solutions and reproduction guide](official_hw3/README.md) |
| Study-group HW1 · Scaling and robust verification | [Walkthrough](hw1-walkthrough.md) · [Worked solutions](hw1-complete-solutions.md) · [Experiment outputs](artifacts/) |
| Stanford Fall 2025 HW1 · Evaluating inference strategies on AIME25 | [Implementation guide](official_hw1/README.md) · [Reference code](official_hw1/reference_solution.py) |
| Study-group sessions 7–9 · Search, evaluation, and self-improvement | [Study-group HW4: ten conceptual questions and answers](docs/hw4-concept-exercises.md) |
| Meeting materials in Chinese | [Notes and walkthroughs](docs/zh-CN/README.md) · [Presentation PDFs](output/pdf/) |

The repository includes detailed lecture notes, a guided homework walkthrough, complete written solutions, dependency-free reference code, tests, and reproducible synthetic experiments.

## Contents

- [`lecture-notes.md`](lecture-notes.md): detailed notes connecting the three lectures and their assigned papers.
- [`hw1-walkthrough.md`](hw1-walkthrough.md): intuition, solution strategies, and common pitfalls for every problem.
- [`hw1-complete-solutions.md`](hw1-complete-solutions.md): full mathematical derivations and a reproducible programming report.
- [`code/`](code): estimators, selectors, process-reward labels, curve fitting, cached sampling, and synthetic environments.
- [`tests/`](tests): standard-library unit tests for the core estimators and theoretical predictions.
- [`artifacts/`](artifacts): generated CSV results and SVG plots.

## Assignment Scope

The supplied assignment is an expanded self-study adaptation, not the verbatim Stanford Fall 2025 homework. The [official Stanford HW1 repository](https://github.com/stanford-cs329a/cs329a-homework1-fall2025-public) focuses on zero-shot evaluation, majority voting, generative reward models, and feedback-based self-improvement on AIME25. This package follows the expanded assignment, which additionally covers pass@k estimation, heavy-tailed scaling laws, process reward models, weak supervision, and verifier exploitation.

## Run the Offline Experiments

```bash
git clone https://github.com/CelistaLu/cs329a-hw1-selfstudy.git
cd cs329a-hw1-selfstudy
python3 -m unittest discover -s tests -v
python3 run_synthetic.py
```

No third-party Python packages are required. The experiment writes two CSV files, two SVG figures, and a numerical summary to `artifacts/`.

## Verified Results

- Run the test command above to check both the synthetic estimators and the official HW1 reference logic.
- With 10,000 synthetic Bernoulli samples, the unbiased pass@k estimator stays within 1% relative error of the analytic value for every `1 <= k <= 100` in the fixed-seed test.
- For the verifier-attack model with `p = 0.1` and `q = 0.001`, the continuous approximation predicts `n* = 45.2803`; the exact discrete optimum is `n = 45`.

## Important Modeling Correction

Problem 1.3(a) claims that equal-variance Gaussian verifier noise yields an accuracy plateau below one. Under the stated assumptions, this is false. The two expected maxima remain separated by the fixed mean gap, while the fluctuations of each Gaussian maximum shrink as `O(1 / sqrt(log n))`. Therefore the probability that the best correct candidate outranks the best incorrect candidate tends to one. A genuine plateau or reversal requires persistent common noise, unequal/heavier tails, correlated candidates, or a systematic verifier exploit.

## Limits of the Reproduction

The full model-based experiments require roughly `200 × 256` generations, ORM/PRM training, multiple heterogeneous verifiers, and adversarial search. Without a specified model, API credentials, GPU budget, dataset split, and generation cache, reporting GSM8K or MATH accuracy would be fabricated. This repository therefore:

- fully implements the estimators and synthetic experiments with known ground truth;
- provides a controlled protocol for the real-model experiments;
- reports only results that were actually executed.

## References

- [Stanford CS329A course page](https://cs329a.stanford.edu/)
- [Large Language Monkeys](https://arxiv.org/abs/2407.21787)
- [How Do Large Language Monkeys Get Their Power (Laws)?](https://arxiv.org/abs/2502.17578)
- [Scaling LLM Test-Time Compute Optimally](https://arxiv.org/abs/2408.03314)
- [Archon](https://arxiv.org/abs/2409.15254)
- [Training Verifiers to Solve Math Word Problems](https://arxiv.org/abs/2110.14168)
- [Let's Verify Step by Step](https://arxiv.org/abs/2305.20050)
- [Math-Shepherd](https://arxiv.org/abs/2312.08935)
- [Shrinking the Generation-Verification Gap with Weak Verifiers](https://arxiv.org/abs/2506.18203)
