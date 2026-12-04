# HW3 | Tool-augmented question answering and deep research

Independent solution to the [official Autumn 2025 notebook](https://github.com/stanford-cs329a/cs329a-homework3-fall2025-public/blob/7fc8c563829237e2efc4a86092694b80227db26c/homework3.ipynb). The [implementation](answers.py) supplies APIManager, MultiLMAgent, and DeepResearchAgent. The generated notebook retains the original evaluation and example research questions.

| Part | Worked design | What to inspect |
| --- | --- | --- |
| 0 · Single call | Generate a direct answer with the specified Together model. | A static model can describe a market but has no observation of a particular closing price. |
| 1a–d · Tools | Search for URLs and extract bounded page text. Look up a dated OHLCV record, ask Wolfram for a computation, or geocode a city and select a local hourly weather record. | Check publication date, exchange trading date, mathematical expression, local hour, and units respectively. Missing observations should reach the model as missing evidence. |
| 1e–f · Router | Select one of four registered functions, validate the arguments against its Pydantic schema, execute it, and condition the answer on the returned record. | A valid function name with a wrong date still yields a wrong answer. Keep the arguments alongside the result. |
| 2a–b · Decomposition and synthesis | Ask for independent lookups, deduplicate them, cap their count, and execute them concurrently. Supply the original question and labeled evidence to the synthesis model. | Two independent city lookups make a weather comparison possible. Preserve units and distinguish missing data from a measured zero. |
| 2c · Fusion | Generate three drafts in parallel with the specified Gemma, Llama, and GPT-OSS models. Give the drafts and original evidence to the fusion model. | A majority of drafts may repeat the same extraction mistake. Resolve numerical disagreements against the tool output. |
| 2d · Refinement | Give the model its evidence history. It can finish or request a targeted follow-up. Stop on a repeated query or the round limit and synthesize the available evidence. | Four rounds allow a later lookup to use an entity learned in an earlier round. |
| 3 · Full workflow | Route simple questions to a single lookup, independent comparisons to decomposition and fusion, and dependent lookups to bounded refinement. | Compare against the full-set zero-shot baseline, using the same grader and questions. The assignment's full-credit threshold is above 70%. |
| 4 · Deep research | Generate focused search questions, collect multiple URLs, deduplicate sources, and synthesize a chronological four-to-five-paragraph report with inline citations. | For each claim, check that the cited page supports it, the event occurred within the requested period, and any forecast is labeled. |

### Worked trace

For a question comparing Chicago and Boston wind speeds at local noon on a historical date, decomposition produces one weather query per city with the same date and hour. Each record contains a measured value and unit. If both values are available in the same units, the synthesis step can identify the windier city and report the difference. If one API lookup fails, the observed city alone cannot settle the comparison. A useful next action is to resolve the failed location and repeat that lookup.

### Reproduce the comparison

From this study repository:

~~~sh
git clone https://github.com/stanford-cs329a/cs329a-homework3-fall2025-public.git /tmp/stanford-hw3
git -C /tmp/stanford-hw3 checkout 7fc8c563829237e2efc4a86092694b80227db26c
python3 tools/prepare_official_notebook.py 3 /tmp/stanford-hw3
~~~

Install the dependencies following the upstream README and configure the environment variables named in the setup cell. Launch hw3-study.ipynb from the upstream checkout so the weather code table is available. The course model identifiers are preserved. Access depends on the provider account and model availability.

The generated notebook compares the four methods on the same debug questions. Accuracy values are fractions throughout, so the plotted bar height for two correct answers out of eight is 0.25. The later full-set cells separately evaluate the baseline and the adaptive pipeline. Record the sample count, correct count, model IDs, grader, and run date when reporting results. Live accuracy, reports on the three research prompts, and the 70% threshold are unverified here.
