# HW1 Walkthrough: Intuition, Strategy, and Pitfalls

This document explains how to approach each problem. Full derivations appear in [`hw1-complete-solutions.md`](hw1-complete-solutions.md).

## Is This the First Homework for Lectures 1–3?

Conceptually, yes. The official course schedule lists Course Overview, Test-Time Compute Scaling, and Robust Verification as Lectures 1–3, and releases Homework 1 with Lecture 4. However, the supplied Markdown assignment is an expanded self-study adaptation rather than the verbatim official homework. It adds substantially more theory, PRM training, weak supervision, and verifier-attack experiments.

---

# Part I — Written Problems

## 1.1 Unbiased pass@k

### Key idea for (a)

Condition on observing (c) correct candidates among (n). When (k) indices are selected uniformly without replacement, all selected candidates are wrong with probability

\[
\frac{\binom{n-c}{k}}{\binom nk}.
\]

Take the complement. Unconditionally, selecting (k) distinct indices from (n) iid Bernoulli trials has the same distribution as observing (k) iid trials, so the expectation equals (1-(1-p)^k).

### Key idea for (b)

Let (f(x)=1-(1-x)^k). For (k>1), (f) is concave. Jensen's inequality gives

\[
E[f(\hat p)]\le f(E\hat p)=f(p),
\]

so the plug-in estimator is downward biased. It is unbiased only at (k=1).

### Key idea for (c)

Zero observed successes do not prove (p=0). A one-sided Clopper–Pearson bound solves

\[
(1-p_U)^n=\delta,
\]

giving (p_U=1-\delta^{1/n}) and a pass@k upper bound (1-\delta^{k/n}). This requires iid samples from a stationary generator.

## 1.2 Heavy-Tailed Difficulty and Power Laws

For a fixed task, failure is ((1-p)^k), which is exponential. Across tasks, integrate over the distribution of (p). The Beta density combines directly with ((1-p)^k), producing a ratio of Beta functions. Then apply

\[
\frac{\Gamma(k+a)}{\Gamma(k+b)}\sim k^{a-b}.
\]

The resulting aggregate failure rate is (Ck^{-\alpha}). The exponent is controlled by the density near (p=0): a small set of extremely hard tasks dominates the tail.

For a counterexample, bound (p) away from zero. If (p\in[0.3,0.9]), every task fails no slower than (0.7^k), so the benchmark saturates exponentially.

## 1.3 Best-of-N Plateau and Reversal

### Important correction to Model A

The expected maximum-score gap does approach (Delta), but the stated conclusion that accuracy plateaus below one is false under equal-variance Gaussian noise. Gaussian maximum fluctuations shrink as (O(1/\sqrt{\log n})), so a fixed positive mean gap eventually dominates and accuracy tends to one.

This is a useful modeling lesson: an expected gap alone does not determine classification accuracy.

### Model B

Separate success into two events:

1. at least one correct candidate exists;
2. no incorrect candidate exploits the verifier.

The first probability rises with (n), while the second falls. Their product is non-monotonic. Differentiate (log A(n)), then substitute (u=(1-p)^n) to solve the optimum cleanly.

For small (q), the safe optimal budget grows only logarithmically in (1/q). Even a rare vulnerability is eventually discovered by sufficiently aggressive best-of-N search.

## 1.4 ORM and PRM Credit Assignment

The question does not specify a policy parameterization. State one explicitly. A convenient choice is a shared Bernoulli logit (p=\sigma(\theta)), for which the score is (s_t=X_t-p).

- ORM is nonzero only when all (T) steps are correct.
- PRM provides signal for every locally correct step.
- Under the symmetric one-dimensional model, their expected gradients have the same sign but optimize different objectives.
- ORM's absolute variance may shrink, but its mean shrinks faster: its relative variance grows exponentially.
- PRM's relative variance falls as (1/T).

Do not write only “ORM variance is larger.” The relevant failure is signal-to-noise ratio and sparse nonzero rewards.

## 1.5 Math-Shepherd Labels

The soft label is a Bernoulli sample mean and is unbiased. The hard label is an “at least one success” event with expectation (1-(1-V)^n), so it is upward biased and saturates toward one.

Hard labels may still work for ranking because the expectation is a strictly increasing transform of (V) when rollout count and policy are fixed. The argument fails under unequal rollout budgets, policy drift, heavy saturation, or when calibrated probabilities are needed.

## 1.6 Weak-Supervision Weights

Write the likelihood ratio for every verifier. Taking logs turns independent evidence into a sum with weight

\[
w_i=\log\frac{\eta_i}{1-\eta_i}.
\]

For unlabeled estimation, define (lambda_i=2\eta_i-1). Conditional independence gives pair moments (C_{ij}=\lambda_i\lambda_j), so three pairwise equations recover three positive (lambda_i)'s.

The main practical failure is correlated errors. Duplicating a verifier does not add information, but an independence model counts the duplicate as new evidence and becomes overconfident.

---

# Part II — Programming Strategy

## Shared Data Schema

Store one record per problem with:

```text
problem_id
prompt
gold_answer
samples[]:
  raw_text
  normalized_answer
  token_count
  is_correct
  orm_score
  prm_step_scores[]
  auxiliary_verifier_scores{}
sampling_config
```

Split by `problem_id`, never by individual completion.

## 2.1 Coverage Scaling

1. Generate 256 cached candidates per task.
2. Count correct candidates (c_i).
3. Use the combinatorial unbiased estimator for every (k).
4. Bootstrap at the problem level.
5. Fit all three curves on (k\le64); test extrapolation at (k=128,256).
6. Define difficulty bins using an independent pilot split.

Temperature should be selected on an accuracy–cost Pareto frontier. Higher temperature may reduce pass@1 while improving difficult-task diversity at larger (k).

## 2.2 Generation–Verification Gap

Evaluate random choice, majority vote, ORM, and oracle on the same candidate cache. Otherwise, changes in generation are confounded with changes in selection.

A quantitative majority-vote failure criterion is

\[
\hat f_{\text{gold}}<\max_{a\ne\text{gold}}\hat f_a.
\]

For the ORM ablation, keep backbone, data, optimizer, steps, and seeds fixed; change only the language-model auxiliary-loss coefficient.

## 2.3 PRM, Weak Supervision, and Reversal

- Generate eight rollouts per prefix and save both soft and hard targets.
- Compare minimum, product, and geometric-mean step aggregation; measure length bias.
- Use genuinely heterogeneous verifier families and inspect residual correlation.
- Inject verifier exploits for every (q), estimate the discrete optimum, and compare it with theory.
- Adversarially optimize format, length, authority cues, repeated conclusions, and prompt injection while independently checking semantic correctness.

## Code Map

| File | Functionality |
|---|---|
| `code/scaling/estimators.py` | pass@k, coverage, bootstrap, majority, best-of-N |
| `code/scaling/selectors.py` | voting, ORM/PRM aggregation, unlabeled three-verifier estimation |
| `code/scaling/prm.py` | Math-Shepherd soft and hard labels |
| `code/scaling/fit.py` | three scaling-curve fits |
| `code/scaling/sampler.py` | pluggable cached sampler and deduplication |
| `code/toy/synthetic.py` | Beta difficulty and verifier Models A/B |
| `tests/test_core.py` | six dependency-free unit tests |
| `run_synthetic.py` | reproducible CSV and SVG generation |

