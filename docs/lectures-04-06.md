# Lectures 4–6 | Feedback, planning, and reinforcement learning

Reading-based study notes for Autumn 2025. The dates, topics, and reading groups follow the [official schedule](https://cs329a.stanford.edu/).

## 4 · Learning from feedback with tools/code · October 3

A language model can propose a plausible next action even when its understanding of the world is wrong. A tool call supplies an observation that can change the next decision. In ReAct, a trajectory alternates reasoning, action, and observation. For a question about a former coach, a search for the championship first identifies the team and season. That observation supplies the name needed for a second lookup. A poor search result can also send the remaining trajectory down the wrong path. [ReAct](https://arxiv.org/abs/2210.03629)

For a coding task, running a candidate yields different kinds of evidence. A syntax error identifies a broken program. A failing test exposes a particular disagreement with the specification. Passing a narrow suite leaves other inputs unexamined. Consider a function that returns the first longest string. Returning the last longest string passes every example with a unique winner. One tie case distinguishes the two programs immediately.

Execution feedback can improve the current solution through editing and retesting. RLEF also uses interaction with execution feedback during training, so that later generations can learn how to make repairs. Constitutional AI draws feedback from written principles, critiques, and preferences. Its evaluator must interpret a normative criterion, while a deterministic test checks a concrete output. The design question in both settings is what desirable behavior the feedback actually rewards.

**Check your understanding.** If pass@3 rises while judge-selected accuracy stays flat, the pool contains useful alternatives. Compare the judge's choice with the passing candidate on each such problem before paying for additional samples.

## 5 · Multi-step reasoning/planning · October 6

Represent a partial solution by its current state, the available actions, observations so far, and a stopping condition. A plan can be a dependency graph. For a comparison of wind speeds in two cities at noon on the same date, the weather lookups are independent. The comparison must wait for both and use compatible units and local times. For a question about the weather in the winner's home city, the winning team must be identified before the location can be resolved.

Tree search keeps several continuations alive. Selection chooses a promising state, expansion proposes actions, evaluation scores the resulting state or rollout, and backup updates the estimates of its ancestors. LATS applies this structure to language-agent decisions with external feedback. Breadth helps when the first action is uncertain. Depth pays off when a sound first action still needs several dependent steps. A noisy evaluator can steer the search toward a convincing but incorrect branch. [Language Agent Tree Search](https://arxiv.org/abs/2310.04406)

The other assigned readings explore different places to spend computation. ADaPT decomposes a subtask when direct execution encounters difficulty. SPRINT studies overlapping planning and execution where dependencies permit it. Adaptive branching varies the search width across states. SWiRL connects multi-step tool use to training with synthetic interaction data. When comparing planners, record task success, calls, wall time, and failures caused by missing prerequisites. Parallel calls can lower latency while leaving total call count unchanged.

**Worked decision.** Suppose the budget allows four lookups. Two independent city lookups can run together. Reserve a third for resolving a missing timezone or a failed result, and stop once both measurements support the comparison. Spending all four up front removes the option to react to a failed lookup.

## 6 · Train time scaling/scaling RL · October 10

Training compute can buy more sampled trajectories, more prompts, longer trajectories, or more parameter updates. These choices affect different bottlenecks. Repeatedly sampling a prompt helps discover rare successful trajectories. Updating on those trajectories can make successful behavior more likely on future attempts. Track accuracy on held-out prompts at a fixed inference budget to determine whether that improvement transfers.

STaR samples rationales and retains those that lead to correct answers. It can also supply the correct answer on failed examples to elicit a rationale, then train the next model on accepted rationales. Checking the final answer makes data collection feasible but leaves a risk that an accepted explanation contains a mistaken intermediate step. [STaR](https://arxiv.org/abs/2203.14465)

DeepSeekMath introduces group relative policy optimization (GRPO). Sample several completions for the same prompt and compare their rewards within that group. For rewards [0, 0, 1, 1], the mean is 0.5 and the population standard deviation is 0.5. The standardized advantages are [-1, -1, 1, 1], ignoring a small numerical stabilizer. An all-correct or all-wrong group gives no within-group outcome contrast. DAPO studies practical scaling choices including dynamic sampling, asymmetric clipping, token-level loss, and shaping the penalty for overlong responses. [DeepSeekMath](https://arxiv.org/abs/2402.03300) · [DAPO](https://arxiv.org/abs/2503.14476)

**Connection across the three lectures.** For the tie-breaking bug, lecture 4 asks which test reveals the error. Lecture 5 asks which repair to try next and when to stop. Lecture 6 asks whether training on many such repair trajectories improves first-attempt performance on fresh problems. These questions require three different measurements: test discrimination, search success per budget, and held-out policy accuracy.
