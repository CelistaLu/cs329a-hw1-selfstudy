# Official CS329A Fall 2025 HW1 Reference Logic

This package contains API-independent reference implementations for the TODO sections in Stanford CS329A's public Fall 2025 Homework 1 notebook.

It covers:

- zero-shot scoring with the notebook's nested sampler output;
- deterministic majority voting over normalized answers;
- generative-verifier prompt construction and return-shape handling;
- generation, critique, regeneration, improvement, and regression tracking;
- accuracy ranking and marginal API-call efficiency calculations.

The code does not contain API credentials or fabricated AIME25 results. Use it with the official public repository and fill empirical tables only after running all 30 problems.

Run the offline tests from the repository root:


```bash
python3 -m unittest discover -s tests -v
```
