# HW2 | Code generation and verification

Independent solution to Stanford's [Autumn 2025 assignment notebook](https://github.com/stanford-cs329a/cs329a-homework2-fall2025-public/blob/f6a763256f1013f49fdddff9cf1c812700f4634a/homework.ipynb). The [reference implementation](answers.py) fills the notebook functions and the unit-test generator. The examples below explain the scoring logic. Live model outputs and benchmark scores require a separate run.

## 1a–b · Single-generation accuracy and error analysis

Generate one complete function per prompt and remove the Markdown fences. Run it against the supplied test suite inside the starter Docker sandbox. Count a problem as correct only when all tests pass. Keep stdout and failed problem indices so that a reported failure can be traced to its input.

A concrete diagnostic example is a strict distance threshold: with inputs [0, 1] and threshold 1, a strict “closer than” contract returns false. A candidate using <= returns true. This constructed example illustrates a boundary error. For the empirical answer, inspect the first failed index, identify an actual failing input, and compare the contract, prediction, and expected output.

## 2a–c · Coverage versus selection

For each problem, take the logical OR of its candidate pass flags, then average over problems. For example, pools [fail, pass, fail] and [fail, fail, fail] give pass@3 of 1/2. A judge choosing the first candidate in each pool scores 0/2. Their difference measures correct candidates lost during selection on this sample.

The notebook evaluates k = 1, 3, 6, 9. With nested prefixes, coverage cannot decrease as k increases. The starter resamples larger pools independently, so a realized curve can dip. The judge sees the specification and numbered candidates, then returns a JSON choice and reason. Invalid indices and abstentions count as failures. Evaluate its choices against the same human tests and the same three-candidate pools used for oracle pass@3.

## 3a–b · Synthetic tests and weak verification

Ask for five distinct tests with ordered arguments, keyword arguments, and an expected value. Run the canonical implementation against the generated suite. Keep indices with five distinct tests that all pass. Missing or duplicate tests cannot establish that the whole requested suite is sound.

For a worked mismatch, consider the strict-threshold example above with a generated expected value of true. The canonical implementation returns false because equality is excluded. This is a misread boundary condition. A real model-generated mismatch must be drawn from the run's rejected suites. Distinguish an incorrect expectation from a candidate bug by running the same input against the canonical solution.

On the retained indices, compare any-pass accuracy on the same pools under human tests and synthetic tests. Suppose a synthetic suite never tests equality. It may accept the <= candidate even after the canonical solution passes every generated test. Report the retained fraction alongside both pass@3 values: filtering changes the population, and agreement with the reference on five inputs says little about coverage of other inputs.

## Run

From this study repository, prepare a fresh checkout with Python 3.11:

~~~sh
git clone https://github.com/stanford-cs329a/cs329a-homework2-fall2025-public.git /tmp/stanford-hw2
git -C /tmp/stanford-hw2 checkout f6a763256f1013f49fdddff9cf1c812700f4634a
python3 tools/prepare_official_notebook.py 2 /tmp/stanford-hw2
~~~

Follow the upstream Docker and dependency setup, set the Together key in the starter's local environment.env, and launch hw2-study.ipynb from that checkout. Start with debug mode and set DEBUG_MODE to False for the full benchmark. Record zero-shot accuracy, pass@3/6/9, judge accuracy, synthetic-suite acceptance, and both retained-subset scores from that run.
