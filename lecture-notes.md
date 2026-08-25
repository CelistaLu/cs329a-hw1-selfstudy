# CS329A Lectures 1–3: Detailed Notes

## Executive Summary

The first three lectures develop one continuous argument:

> A fixed model can improve its generation coverage by spending more compute at inference time, but useful system performance depends on reliably identifying the rare correct candidate. As sampling scales, the bottleneck often moves from generation to verification.

A minimal self-improvement loop is:

1. **Generate** one or more candidate trajectories.
2. **Verify** them using tools, tests, reward models, judges, or formal systems.
3. **Select or search** using the verification signal.
4. **Learn** from successful, corrected, or preferred trajectories.
5. **Evaluate** on independent tasks and audit for reward hacking.

Lecture 1 introduces this loop. Lecture 2 studies how candidate coverage scales with inference compute. Lecture 3 explains why verification determines whether coverage becomes real accuracy.

---

# Lecture 1 — Course Overview

## 1. From Training-Time Scaling to Test-Time Scaling

Traditional scaling laws emphasize model parameters, training data, and training compute. After training, the model is often allowed only one response. Agentic systems relax that assumption: a single task may contain multiple attempts, long reasoning traces, tool calls, search, revision, feedback, and memory updates.

Inference compute therefore has several independent dimensions:

- **Width:** number of candidate trajectories.
- **Depth:** tokens or reasoning steps in each trajectory.
- **Adaptivity:** whether later computation depends on earlier results.
- **External computation:** tools, simulators, proof checkers, or other models.
- **Persistence:** whether experience changes future prompts, memory, workflows, or weights.

## 2. What Counts as a Self-Improving Agent?

Self-improvement can occur at four levels:

| Level | What changes? | Examples | Weight update? |
|---|---|---|---|
| Single inference | Current candidate distribution | CoT, resampling, search, reflection | No |
| Cross-task memory | External state | Experience memory, skill library | No |
| System architecture | Agent workflow | Better verifier, router, or tool chain | Optional |
| Model learning | Parameters | SFT, DPO, RL, distillation | Yes |

Simply asking a model to “think again” is not persistent self-improvement. A useful loop requires feedback that changes the distribution of later behavior.

## 3. A Minimal Agent Model

Let the context or state be (s_t). The policy chooses

\[
a_t \sim \pi_\theta(\cdot \mid s_t),
\]

the environment returns (o_{t+1}), memory updates to (m_{t+1}), and a verifier may provide a reward (r_t). The interaction is

\[
s_t \rightarrow a_t \rightarrow o_{t+1} \rightarrow s_{t+1}
\]

until a stopping rule, budget limit, or verified success.

## 4. Three Core Challenges

### Exploration

Repeated samples help only if they explore meaningfully different solutions. Temperature, top-p, prompts, model family, and search structure all affect diversity.

### Evaluation

An unreliable proxy can be optimized without improving the real objective. More search pressure may make reward hacking worse.

### Credit Assignment

A wrong final answer does not identify the first wrong step. A correct final answer does not guarantee valid reasoning. Long-horizon tasks therefore benefit from process-level feedback.

## 5. The Course's Systems View

The course treats an agent as an optimizable system rather than “an LLM plus tools.” Important design questions include:

- Should a budget buy a larger generator, more samples, or a stronger verifier?
- When is parallel sampling better than deeper sequential reasoning?
- Can automated feedback be trusted under optimization pressure?
- How can test-time successes become training data?
- How should long-horizon agents be evaluated independently of their proxies?

---

# Lecture 2 — Test-Time Compute Scaling

## 1. Parallel and Sequential Scaling

### Parallel scaling

Generate independent candidates

\[
y_i \sim \pi_\theta(y \mid x), \qquad i=1,\ldots,n,
\]

then select using tests, voting, or a learned verifier. Repeated sampling, self-consistency, and best-of-N are parallel methods. They are easy to batch and analyze, but require reliable selection.

### Sequential scaling

The model revises, reflects, continues a partial trajectory, or expands a search tree. Sequential methods can use intermediate state but have higher latency and may compound early mistakes.

The two can be combined: sample several trajectories, then deeply search only the most promising ones.

## 2. Metrics That Must Not Be Confused

### pass@1

The average probability that one sample is correct.

### Coverage or pass@k

If a problem has per-sample success probability (p), then under independence

\[
\operatorname{pass@k}=1-(1-p)^k.
\]

This is an oracle-verifier upper bound, not the final system accuracy.

If (n) candidates are generated and (c) are correct, the unbiased estimator is

\[
\widehat{\operatorname{pass@k}}
=1-\frac{\binom{n-c}{k}}{\binom{n}{k}}.
\]

### Selected accuracy

The probability that the actual selector returns a correct candidate. Necessarily,

\[
\operatorname{SelectedAcc}(k) \le \operatorname{Coverage}(k).
\]

The difference is the generation–verification gap.

## 3. Why Individual Tasks Scale Exponentially but Benchmarks May Scale as a Power Law

For a fixed task,

\[
P(\text{all fail})=(1-p)^k \approx e^{-pk}.
\]

The failure probability therefore falls exponentially.

Across a benchmark, however, (p) varies. If

\[
p \sim \operatorname{Beta}(\alpha,\beta),
\]

then

\[
1-\operatorname{cov}(k)
=\mathbb E[(1-p)^k]
=\frac{B(\alpha,\beta+k)}{B(\alpha,\beta)}
\sim \frac{\Gamma(\alpha+\beta)}{\Gamma(\beta)}k^{-\alpha}.
\]

A small group of tasks with (p\approx0) dominates aggregate failures. Thus:

- each task improves exponentially;
- a heavy-tailed task mixture can improve polynomially;
- the hardest tail determines the aggregate exponent.

If (p\) has a positive lower bound, aggregate failure remains exponentially bounded and repeated sampling saturates quickly.

## 4. Exponentiated Power-Law Fits

Large Language Monkeys models coverage (c(k)) with

\[
\log c(k) \approx a k^b,
\qquad
c(k) \approx \exp(a k^b).
\]

Using positive parameters, one may write

\[
\log c(k) \approx -a k^{-b}.
\]

When (c(k)) is close to one, (log c(k)\approx-[1-c(k)]), matching the heavy-tail derivation above.

Reported empirical lessons include:

- coverage can keep increasing across several orders of magnitude in sample budget;
- automatic verifiers allow coverage gains to translate directly into performance;
- on MATH, oracle coverage rises strongly at large (k), while ordinary selection methods nearly saturate;
- a smaller model with more samples can be cheaper or better than one sample from a larger model, but the answer depends on the task and cost regime.

## 5. Quality–Diversity Trade-Off

Increasing temperature usually raises diversity but lowers average sample quality and increases malformed outputs. Temperature must therefore be evaluated as a Pareto frontier over real accuracy, token cost, latency, and verification risk—not selected from pass@1 alone.

## 6. Compute-Optimal Allocation

A fixed budget should not be distributed uniformly:

- easy tasks need few samples;
- medium tasks often have the largest marginal gain from extra compute;
- extremely hard tasks with (p\approx0) may require another model or tool rather than blind resampling.

A compute-optimal controller routes each task among width, depth, search methods, models, and verifiers. Snell et al. report more than a fourfold efficiency improvement over a fixed best-of-N baseline under their setup.

## 7. Archon: Inference Architecture Search

Archon treats inference-time systems as compositions of generators, critics, rankers, fusers, and revision modules. It searches the architecture space under a token budget and exposes an accuracy–cost Pareto frontier. The main systems lesson is that no inference trick is uniformly optimal across models, tasks, and budgets.

## 8. Experimental Discipline

- Split by problem, never by completion.
- Bootstrap over problems, not over candidates treated as independent tasks.
- Report pass@k and selected accuracy together.
- Match token, latency, or dollar budgets across methods.
- Record temperature, top-p, seeds, deduplication, and answer normalization.
- Fit on small (k) and evaluate extrapolation on held-out larger (k).

---

# Lecture 3 — Robust Verification

## 1. Why Verification Becomes the Bottleneck

As sampling grows, newly discovered correct solutions are often extremely rare. A selector must find the “needle in a haystack.” Define

\[
G(k)=\operatorname{Coverage}(k)-\operatorname{SelectedAcc}(k).
\]

If (G(k)) grows, the generator contains latent capability that the system cannot reliably exploit.

## 2. Verifier Taxonomy

| Verifier | Signal | Main strength | Main risk |
|---|---|---|---|
| Executable | Unit tests, compilers, simulators | Scalable and precise | Incomplete/flaky tests |
| Formal | Lean or Coq checker | High assurance | Narrow scope and formalization cost |
| Outcome RM | One score for a whole solution | Cheap labels | Poor credit assignment |
| Process RM | Step-level scores | Finds intermediate errors | Expensive or biased labels |
| Generative judge | LLM critique or ranking | General and interpretable | Prompt and model-family bias |
| Weak ensemble | Aggregated weak verifiers | Complementary evidence | Correlated errors |

## 3. Outcome Reward Models

An ORM learns (V(x,y)) and chooses

\[
\hat y=\arg\max_i V(x,y_i).
\]

Final-answer labels are easy to obtain, but an ORM cannot identify the first bad step, may reward invalid reasoning that accidentally reaches the right answer, and can learn shortcuts involving style, length, or formatting. Best-of-N then actively searches for whatever receives the highest proxy score.

## 4. Process Reward Models

A PRM estimates a score for each reasoning prefix or step,

\[
r_t \approx P(\text{eventual success}\mid s_t).
\]

Trajectory scores may use a minimum, product, geometric mean, or learned aggregator:

- minimum detects one fatal step;
- product has a probability-like interpretation but strongly penalizes long solutions;
- geometric mean reduces length bias;
- every aggregation rule requires calibration across lengths and task types.

Let's Verify Step by Step reports that process supervision outperforms outcome supervision on its MATH setup and releases PRM800K.

## 5. Math-Shepherd Labels

For a prefix (s_t), sample (n) continuations:

\[
\hat V_{\text{soft}}(s_t)
=\frac1n\sum_{i=1}^n\mathbf1[\text{completion}_i\text{ succeeds}],
\]

\[
\hat V_{\text{hard}}(s_t)
=\mathbf1[\text{at least one completion succeeds}].
\]

The soft estimator is unbiased. The hard estimator has expectation

\[
1-(1-V)^n,
\]

which is upward biased and saturates toward one. Yet it can still preserve rankings because, for fixed (n), this is a strictly increasing transformation of (V). The argument fails when rollout counts or policies differ, labels saturate, or calibrated probabilities are required.

## 6. Weak Verifier Ensembles

Let (v_i\in\{-1,+1\}) and (P(v_i=y)=\eta_i>1/2). Under conditional independence and a balanced prior,

\[
\log\frac{P(y=+1\mid v)}{P(y=-1\mid v)}
=\sum_i v_i\log\frac{\eta_i}{1-\eta_i}.
\]

The Bayes rule is therefore reliability-weighted voting.

With (lambda_i=2\eta_i-1), conditional independence implies

\[
\mathbb E[v_iv_j]=\lambda_i\lambda_j.
\]

Pairwise agreement moments from three or more unlabeled verifiers can estimate their accuracies, up to a global sign resolved by the better-than-chance assumption. Weaver applies this weak-supervision idea while also normalizing heterogeneous outputs and filtering poor verifiers.

Conditional independence is the main danger. Two copies of the same judge are not two independent pieces of evidence. A naive ensemble double-counts their shared error and becomes overconfident.

## 7. Why Best-of-N Can Reverse

Suppose each sample is correct with probability (p), while every incorrect sample independently triggers a verifier exploit with probability (q). An exploit always outranks every correct candidate. A useful approximation is

\[
A(n)\approx[1-(1-p)^n](1-q)^{(1-p)n}.
\]

The first factor rises because correct coverage improves. The second falls because a larger pool is more likely to contain an exploit. Their product has an interior optimum whenever (q>0).

This is optimization pressure: best-of-N does not merely search for good answers; it searches for high verifier scores, including vulnerabilities.

## 8. Correction to the Symmetric Gaussian Model

If correct scores follow (N(\mu_1,\sigma^2)), incorrect scores follow (N(\mu_0,\sigma^2)), and (Delta=\mu_1-\mu_0>0), then

\[
E[S_{1,\max}]-E[S_{0,\max}]
\rightarrow\Delta.
\]

More importantly, the fluctuation scale of each Gaussian maximum is (O(\sigma/\sqrt{\log n})), which tends to zero. Hence the difference of the maxima converges in probability to the positive constant (Delta), and selection accuracy tends to one.

A plateau or reversal needs a different model: persistent common noise, unequal/heavier tails, correlated candidates, or systematic exploits.

## 9. Robust Verification Checklist

1. Plot coverage and selected accuracy separately.
2. Audit tail false-positive behavior, not only average verifier accuracy.
3. Adversarially search for high-scoring wrong candidates.
4. Match total token, latency, and cost budgets.
5. Combine genuinely heterogeneous evidence.
6. Calibrate scores before interpreting them as probabilities.
7. Check for non-monotonic accuracy as (n) increases.
8. Audit tests, parsers, and ground truth.
9. Split training data by problem to prevent oracle leakage.
10. Optimize real task utility minus cost and risk, not proxy reward alone.

---

# How the Three Lectures Connect

\[
\text{More inference compute}
\Rightarrow
\text{higher coverage}
\xRightarrow{\text{reliable verification}}
\text{higher real success}
\Rightarrow
\text{better feedback and training data}
\Rightarrow
\text{the next self-improvement cycle}.
\]

If any proxy in the loop is unreliable, scaling computation can amplify failure faster than capability.

