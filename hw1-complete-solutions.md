# HW1: Test-Time Compute Scaling and Robust Verification — Complete Solutions

This document answers the expanded self-study assignment. Written derivations are complete; the programming section reports executed synthetic results and provides a controlled protocol for experiments that require an actual language model.

---

# Part I — Written Problems

## Problem 1.1: An Unbiased pass@k Estimator

### (a) Proof of unbiasedness

Let (X_1,\ldots,X_n\overset{iid}{\sim}\operatorname{Bernoulli}(p)) be candidate correctness and (C=\sum_iX_i). Conditional on (C=c), choose (k) candidates uniformly without replacement. The conditional probability that all selected candidates are wrong is

\[
P(\text{all fail}\mid C=c)=\frac{\binom{n-c}{k}}{\binom nk}.
\]

Therefore the conditional probability of at least one success is

\[
1-\frac{\binom{n-c}{k}}{\binom nk}.
\]

Unconditionally, choosing (k) distinct indices from (n) iid trials has the same joint distribution as observing any (k) iid Bernoulli trials. Thus

\[
P(\text{at least one success})=1-(1-p)^k.
\]

The law of total expectation gives

\[
E_C\left[1-\frac{\binom{n-C}{k}}{\binom nk}\right]
=1-(1-p)^k.
\]

Hence the estimator is unbiased.

### (b) Bias of the plug-in estimator

Let (f(x)=1-(1-x)^k). For (k>1),

\[
f''(x)=-k(k-1)(1-x)^{k-2}\le0,
\]

so (f) is concave. Since (E[\hat p]=p), Jensen's inequality yields

\[
E[1-(1-\hat p)^k]
=E[f(\hat p)]
\le f(E\hat p)
=1-(1-p)^k.
\]

**Conclusion:** for (k>1), the plug-in estimator is downward biased. It is unbiased when (k=1).

### (c) A nontrivial upper bound when (c=0)

If all (n) samples fail, then

\[
P(C=0\mid p)=(1-p)^n.
\]

Set ((1-p_U)^n=\delta). A one-sided Clopper–Pearson upper confidence bound is

\[
p_U=1-\delta^{1/n}.
\]

Because pass@k is increasing in (p), with confidence (1-\delta),

\[
\operatorname{pass@k}\le1-(1-p_U)^k=1-\delta^{k/n}.
\]

This requires iid samples from a fixed generator distribution. A Bayesian alternative uses a Beta prior and reports a posterior upper quantile, but then the result depends on the prior.

---

## Problem 1.2: Why Aggregate Coverage Follows a Power Law

### (a) Beta integral

For (p\sim\operatorname{Beta}(\alpha,\beta)),

\[
f(p)=\frac{p^{\alpha-1}(1-p)^{\beta-1}}{B(\alpha,\beta)}.
\]

Therefore

\[
\begin{aligned}
1-\operatorname{cov}(k)
&=E[(1-p)^k]\\
&=\frac1{B(\alpha,\beta)}
\int_0^1p^{\alpha-1}(1-p)^{\beta+k-1}\,dp\\
&=\frac{B(\alpha,\beta+k)}{B(\alpha,\beta)}.
\end{aligned}
\]

Using (B(x,y)=\Gamma(x)\Gamma(y)/\Gamma(x+y)),

\[
1-\operatorname{cov}(k)
=\frac{\Gamma(\alpha+\beta)\Gamma(\beta+k)}
{\Gamma(\beta)\Gamma(\alpha+\beta+k)}.
\]

### (b) Asymptotic power law

Stirling's formula implies

\[
\frac{\Gamma(k+a)}{\Gamma(k+b)}\sim k^{a-b}.
\]

With (a=\beta) and (b=\alpha+\beta),

\[
\frac{\Gamma(\beta+k)}{\Gamma(\alpha+\beta+k)}\sim k^{-\alpha}.
\]

Hence

\[
1-\operatorname{cov}(k)\sim Ck^{-\alpha},
\qquad
C=\frac{\Gamma(\alpha+\beta)}{\Gamma(\beta)}.
\]

The exponent is determined by the density near (p=0); (eta) affects the constant and finite-(k) behavior.

### (c) Exponentiated power law

Let (arepsilon_k=1-\operatorname{cov}(k)\sim Ck^{-\alpha}). Since (arepsilon_k\to0),

\[
\log\operatorname{cov}(k)
=\log(1-\varepsilon_k)
=-\varepsilon_k+O(\varepsilon_k^2)
\approx-Ck^{-\alpha}.
\]

Thus in

\[
\log\operatorname{cov}(k)\approx-ak^{-b},
\]

the asymptotic mapping is

\[
a=\frac{\Gamma(\alpha+\beta)}{\Gamma(\beta)},
\qquad b=\alpha.
\]

### (d) Counterexample without a hard-task tail

Let (p\sim\operatorname{Uniform}[a,b]) with (a=0.3), (b=0.9). Then

\[
\begin{aligned}
1-\operatorname{cov}(k)
&=\frac1{b-a}\int_a^b(1-p)^k\,dp\\
&=\frac{(1-a)^{k+1}-(1-b)^{k+1}}{(b-a)(k+1)}\\
&=\frac{0.7^{k+1}-0.1^{k+1}}{0.6(k+1)}.
\end{aligned}
\]

The dominant term is (0.7^{k+1}/[0.6(k+1)]), which is exponentially decreasing up to a polynomial prefactor. A benchmark whose task success probabilities are bounded away from zero saturates quickly.

---

## Problem 1.3: The Generation–Verification Gap

### (a) Model A and a correction

The expected numbers of correct and incorrect candidates are approximately (pn) and ((1-p)n). The Gaussian extreme-value approximation gives

\[
E[S_{1,\max}]\approx\mu_1+\sigma\sqrt{2\log(pn)},
\]

\[
E[S_{0,\max}]\approx\mu_0+\sigma\sqrt{2\log((1-p)n)}.
\]

Therefore

\[
\begin{aligned}
E[S_{1,\max}]-E[S_{0,\max}]
&\approx\Delta+\sigma\sqrt2
\left(\sqrt{\log(pn)}-\sqrt{\log((1-p)n)}\right)\\
&=\Delta+\sigma\sqrt2\,
\frac{\log[p/(1-p)]}
{\sqrt{\log(pn)}+\sqrt{\log((1-p)n)}}\\
&\longrightarrow\Delta.
\end{aligned}
\]

However, the assignment's claim that selection accuracy approaches a plateau below one is false under the stated model. The fluctuation scale of a Gaussian maximum is

\[
O\left(\frac{\sigma}{\sqrt{\log n}}\right)\to0.
\]

Thus

\[
S_{1,\max}-S_{0,\max}\xrightarrow{p}\Delta>0,
\]

and selection accuracy tends to one. A genuine plateau requires persistent common noise, unequal tails, or candidate correlation. A reversal can arise from systematic exploits as in Model B.

### (b) Model B approximation and exact formula

The proposed approximation is

\[
A(n)\approx[1-(1-p)^n](1-q)^{(1-p)n}.
\]

It uses two approximations:

1. the presence of a correct candidate and the absence of an exploit are treated as approximately independent;
2. the random number of incorrect candidates is replaced by its expectation ((1-p)n).

It also assumes that any exploit outranks every correct candidate and that, without exploits, the verifier successfully selects a correct candidate whenever one exists.

The exact probability under the categorical model is

\[
A_{\text{exact}}(n)
=\left[1-(1-p)q\right]^n
-\left[(1-p)(1-q)\right]^n.
\]

The first term is the probability of no exploited incorrect candidate; the second subtracts cases with neither an exploit nor a correct candidate.

### (c) Optimal sample count

Let (r=1-p). Then

\[
A(n)=(1-r^n)(1-q)^{rn}.
\]

Differentiate the log:

\[
\frac{d}{dn}\log A(n)
=\frac{-r^n\log r}{1-r^n}+r\log(1-q).
\]

Set the derivative to zero and let (u=r^{n^\star}):

\[
\frac{u\log(1/r)}{1-u}
=r\log\frac1{1-q}.
\]

Define

\[
a=\frac{r\log[1/(1-q)]}{\log(1/r)}.
\]

Then (u=a/(1+a)), so

\[
n^\star=\frac{\log[a/(1+a)]}{\log r}.
\]

For (q\ll1), (a\approx rq/\log(1/r)), yielding

\[
\boxed{
n^\star\approx
\frac{\log\left(\frac{\log(1/r)}{rq}\right)}{\log(1/r)}
},
\qquad r=1-p.
\]

The function is non-monotonic because (A(0)=0), (A(n)>0) at finite positive (n), and (A(n)\to0) as (n\to\infty) whenever (q>0).

### (d) Numerical result

For (p=0.1), (q=10^{-3}), and (r=0.9),

\[
n^\star=45.2803.
\]

| Sample count | Approximate accuracy |
|---:|---:|
| 45.2803 | 0.951912 |
| 45 | approximately 0.9519 |
| 10,000 | 0.000122855 |

Even a per-error exploit probability of only (10^{-3}) becomes overwhelming under 10,000 attempts. Reducing tail false positives changes the safe operating range; merely increasing (n) searches the fixed verifier more aggressively and eventually discovers its vulnerabilities.

---

## Problem 1.4: ORM and PRM Credit Assignment

Assume binary step correctness (X_t\sim\operatorname{Bernoulli}(p)), with shared logit (p=\sigma(\theta)). The score function is

\[
s_t=\nabla_\theta\log\pi_\theta(X_t)=X_t-p.
\]

### (a) Expected gradients

The estimators are

\[
g_{\mathrm{ORM}}=R\sum_{t=1}^Ts_t,
\qquad
R=\prod_{t=1}^TX_t,
\]

\[
g_{\mathrm{PRM}}=\sum_{t=1}^TX_ts_t.
\]

ORM is nonzero only when all steps are correct. On that event,

\[
g_{\mathrm{ORM}}=T(1-p)R,
\]

so

\[
E[g_{\mathrm{ORM}}]=T(1-p)p^T
=\nabla_\theta p^T
=\nabla_\theta E[R].
\]

Since (X_t(X_t-p)=X_t(1-p)),

\[
E[g_{\mathrm{PRM}}]
=Tp(1-p)
=\nabla_\theta(Tp)
=\nabla_\theta E\left[\sum_tX_t\right].
\]

Their difference is

\[
E[g_{\mathrm{PRM}}]-E[g_{\mathrm{ORM}}]
=T(1-p)(p-p^T).
\]

In this symmetric one-dimensional model both expectations are positive, so they have the same sign, but they optimize different objectives. PRM rewards locally correct steps even when the full trajectory fails.

### (b) Variance and signal-to-noise ratio

Because (R\sim\operatorname{Bernoulli}(p^T)),

\[
\operatorname{Var}(g_{\mathrm{ORM}})
=T^2(1-p)^2p^T(1-p^T).
\]

Its relative variance is

\[
\frac{\operatorname{Var}(g_{\mathrm{ORM}})}{E[g_{\mathrm{ORM}}]^2}
=\frac{1-p^T}{p^T}
=\Theta(p^{-T}).
\]

The absolute variance shrinks for fixed (p<1), but the mean shrinks faster; almost all trajectories produce zero signal.

For PRM,

\[
g_{\mathrm{PRM}}=(1-p)\sum_{t=1}^TX_t,
\]

so

\[
\operatorname{Var}(g_{\mathrm{PRM}})
=Tp(1-p)^3
=\Theta(T),
\]

and

\[
\frac{\operatorname{Var}(g_{\mathrm{PRM}})}{E[g_{\mathrm{PRM}}]^2}
=\frac{1-p}{Tp}
=\Theta(T^{-1}).
\]

Long chains make outcome rewards exponentially sparse, whereas process rewards provide dense local information.

### (c) Error-canceling arithmetic example

Compute

\[
\frac{12}{3}+(8-5).
\]

An invalid trajectory with the correct final answer is:

1. (12/3=3). Incorrect; it should be 4.
2. (8-5=4). Incorrect; it should be 3.
3. (3+4=7), so the final answer is 7.

An ORM that checks only the final answer labels the trajectory positive. A PRM detects the two incorrect intermediate steps. Rejection-sampling fine-tuning on this trace would train the model to imitate invalid arithmetic and make reasoning reliability worse.

---

## Problem 1.5: Bias in Math-Shepherd Labels

Let (Z_i\overset{iid}{\sim}\operatorname{Bernoulli}(V)). Then

\[
E[\hat V_{\text{soft}}]
=E\left[\frac1n\sum_iZ_i\right]=V.
\]

For the hard target,

\[
E[\hat V_{\text{hard}}]
=P(\exists i:Z_i=1)
=1-(1-V)^n.
\]

For (0<V<1) and (n>1), this exceeds (V), increases with (n), and approaches one.

Hard labels can nevertheless preserve best-of-N ranking because (h(V)=1-(1-V)^n) is strictly increasing when (n) is fixed. This requires a fixed rollout count and policy, enough data to overcome label noise, no severe saturation, and a downstream objective that values ranking rather than calibrated probabilities.

---

## Problem 1.6: Optimal Weak-Supervision Weights

### (a) Posterior log odds

Under a balanced prior and conditional independence,

\[
\frac{P(y=+1\mid v)}{P(y=-1\mid v)}
=\prod_{i=1}^m
\left(\frac{\eta_i}{1-\eta_i}\right)^{v_i}.
\]

Taking logs,

\[
\log\frac{P(y=+1\mid v)}{P(y=-1\mid v)}
=\sum_i v_i\log\frac{\eta_i}{1-\eta_i}.
\]

Thus

\[
\hat y=\operatorname{sign}\left(\sum_iw_iv_i\right),
\qquad
w_i=\log\frac{\eta_i}{1-\eta_i}.
\]

For an imbalanced prior, add the prior log-odds as an intercept.

### (b) Unlabeled estimation for three verifiers

Let

\[
\lambda_i=E[v_iy]=2\eta_i-1>0.
\]

Conditional independence gives

\[
C_{12}=\lambda_1\lambda_2,
\quad C_{13}=\lambda_1\lambda_3,
\quad C_{23}=\lambda_2\lambda_3.
\]

Therefore

\[
\lambda_1=\sqrt{\frac{C_{12}C_{13}}{C_{23}}},
\quad
\lambda_2=\sqrt{\frac{C_{12}C_{23}}{C_{13}}},
\quad
\lambda_3=\sqrt{\frac{C_{13}C_{23}}{C_{12}}},
\]

and

\[
\eta_i=\frac{1+\lambda_i}{2}.
\]

### (c) Correlated-verifier counterexample

Suppose two verifiers are exact copies and have true accuracy (eta=0.6). Observing ((v_1,v_2)=(+1,+1)) is only one piece of evidence, so the true posterior under a balanced prior remains 0.6.

The naive independence model assigns each copy weight (log(0.6/0.4)=\log1.5). The total log-odds is (log2.25), implying posterior

\[
\frac{2.25}{1+2.25}=0.6923.
\]

It systematically inflates confidence. Adding more copies would make the reported confidence approach one without adding information.

---

# Part II — Programming Work

## Implemented Structure

```text
code/
├── scaling/
│   ├── sampler.py
│   ├── estimators.py
│   ├── selectors.py
│   ├── prm.py
│   └── fit.py
└── toy/
    └── synthetic.py
tests/test_core.py
run_synthetic.py
```

The six executed tests cover pass@k edge cases, the 10,000-sample accuracy requirement, Math-Shepherd labels, weak-supervision recovery, analytic Beta coverage, and the verifier-attack optimum.

## 2.1 Coverage Scaling

### Controlled real-model protocol

1. Select 200 fixed-seed GSM8K test problems.
2. Use problem-level train/validation splits for ORM/PRM; no test problem may enter training.
3. Generate 256 candidates per task at temperatures 0.6, 0.8, and 1.0 with `top_p=0.95`.
4. Cache raw text, normalized answers, token counts, correctness, and seeds.
5. For every (k), estimate

   \[
   \hat c(k)=\frac1M\sum_i
   \left(1-\frac{\binom{256-c_i}{k}}{\binom{256}{k}}\right).
   \]

6. Use 2,000 problem-level bootstrap replicates for 95% intervals.
7. Fit the three models on (k\le64); evaluate at (k=128,256).
8. Define difficulty quartiles on an independent pilot split.

The offline experiment computes analytic coverage for (p\sim\operatorname{Beta}(0.7,4)) at (k=1,\ldots,256). The asymptotic failure exponent is (b=0.7). Results are in `artifacts/coverage_beta_0.7_4.0.csv` and `artifacts/coverage_curve.svg`.

### R1: Temperature

Without a real generator run, no empirical exponent should be invented. The hypothesis is that raising temperature can lower pass@1 while improving difficult-task diversity at larger (k). Select temperature from the nondominated frontier of selected accuracy versus total tokens, latency, and cost.

### R2: Extrapolating from the exponent

If failure is (F(k)=Ck^{-b}), then

\[
\frac{F(10^4)}{F(10^2)}=10^{-2b}.
\]

For (b=0.7), failure becomes (10^{-1.4}\approx3.98\%) of its earlier value, a 25.1-fold reduction for a 100-fold increase in samples. The decision depends on whether the marginal task value exceeds added compute, latency, and verifier risk.

## 2.2 Quantifying the Generation–Verification Gap

Evaluate random choice, majority vote, ORM, and oracle on the same cached candidate sets. Define

\[
G(k)=\operatorname{pass@k}
-\operatorname{Accuracy}_{\text{selector}}(k).
\]

A quantitative majority-vote failure condition is

\[
\hat f_{\text{gold}}<\max_{a\ne\text{gold}}\hat f_a,
\]

with margin

\[
m=\hat f_{\text{gold}}-\max_{a\ne\text{gold}}\hat f_a.
\]

Train the ORM with

\[
\mathcal L=\mathcal L_{\mathrm{BCE}}+\lambda\mathcal L_{\mathrm{LM}}.
\]

For the ablation, keep the backbone, data, optimizer, training steps, and seeds fixed; set only (lambda=0). Report accuracy, AUROC, calibration error, and best-of-N curves.

Failure analysis should distinguish at least: style/length shortcuts, fluent local reasoning errors, correct answers outside the training style, parser failures, and shared common wrong answers.

A minimal generator–verifier size study uses a 2×2 design: small/large generator by small/medium verifier, with the same 100 problems, 32 candidates, prompt, temperature, token budget, normalization, and training data.

## 2.3 PRM and Verifier Reversal

### A. Math-Shepherd

For eight rollouts per prefix,

\[
y_t^{\text{soft}}=\frac{\#\text{successful rollouts}}8,
\qquad
y_t^{\text{hard}}=\mathbf1[\#\text{successful rollouts}>0].
\]

The code implements both labels and minimum, product, and geometric-mean aggregation. Minimum is a useful primary score for detecting a fatal step; geometric mean should be reported as a length-robust sensitivity check.

### B. Weak supervision

Use genuinely heterogeneous evidence: ORM, PRM, self-consistency frequency, and a symbolic or unit-test checker. If an LLM judge is added, prefer a different model family. The three-verifier moment estimator recovers synthetic accuracies `(0.6, 0.7, 0.9)` in the unit test. For four or more verifiers, fit all pair moments and inspect residual correlations.

### C. Executed reversal experiment

For (p=0.1) and (q\in\{0,10^{-3},10^{-2},10^{-1}\}), the repository generates approximate and exact curves in `artifacts/attack_reversal.csv` and `artifacts/attack_reversal.svg`.

For (q=10^{-3}):

| Quantity | Result |
|---|---:|
| Continuous approximate (n^\star) | 45.2803 |
| Approximate (A(n^\star)) | 0.951912 |
| Exact discrete optimum | 45 |
| Approximate (A(10,000)) | 0.000122855 |

The 0.2803-sample difference comes from continuous relaxation, replacing random incorrect counts by their expectation, and factorizing dependent events.

Real verifier exploits may arise from style, length, formatting, data contamination, parser bugs, incomplete tests, same-family judge bias, prompt injection, or out-of-distribution phrasing. A real three-example adversarial report requires an actual trained verifier and score interface; examples should not be fabricated.

### R5: Budget allocation

Use risk-adjusted marginal utility

\[
J(a)=
\frac{V\,\Delta\operatorname{Acc}_{\text{real}}(a)
-\lambda_{\text{lat}}\Delta\operatorname{Latency}(a)
-\lambda_{\text{risk}}\Delta\operatorname{AttackRate}(a)}
{\Delta\operatorname{Cost}(a)}.
\]

- Invest in verification when the generation–verification gap grows or best-of-N reverses.
- Invest in more samples when verification is near-oracle and coverage is still improving.
- Invest in a larger generator when many tasks have (p\approx0) and sampling extrapolation is poor.

Real selected accuracy and attack rate—not pass@k alone—must drive the decision.

---

# Reproduction

```bash
python3 -m unittest discover -s tests -v
python3 run_synthetic.py
```

Generated artifacts:

- `artifacts/coverage_beta_0.7_4.0.csv`
- `artifacts/coverage_curve.svg`
- `artifacts/attack_reversal.csv`
- `artifacts/attack_reversal.svg`
- `artifacts/summary.txt`

