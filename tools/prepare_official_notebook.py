"""Build a solved notebook beside a clean pinned upstream assignment notebook."""
import argparse
import ast
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PINS = {2: "f6a763256f1013f49fdddff9cf1c812700f4634a", 3: "7fc8c563829237e2efc4a86092694b80227db26c"}


def prepare(n, folder):
    revision = subprocess.check_output(["git", "-C", folder, "rev-parse", "HEAD"], text=True).strip()
    if revision != PINS[n]:
        raise ValueError(f"Expected starter revision {PINS[n]}")
    source = folder / ("homework.ipynb" if n == 2 else "homework3.ipynb")
    notebook = json.loads(source.read_text())
    module = ROOT / f"official_hw{n}" / "answers.py"
    for i, cell in enumerate(notebook["cells"]):
        if n == 2 and i in (22, 47):
            analysis = ("A candidate that uses an inclusive threshold fails a strict boundary condition. "
                        "Compare the failing inputs below with their contracts before assigning a cause."
                        if i == 22 else
                        "For HumanEval/0, a generated test expecting true for [0, 1] with threshold 1 "
                        "would contradict the strict inequality in the specification. This worked example "
                        "illustrates a misread requirement. Use the preceding run output for an observed mismatch.")
            body = "".join(cell["source"])
            cell["source"] = body.replace('<span style="color:red">YOUR ANSWER HERE</span>', analysis).splitlines(keepends=True)
        if cell["cell_type"] != "code":
            continue
        code = "".join(cell["source"])
        if n == 2:
            names = {"calculate_accuracy", "k_shot_acc", "LLMJudge", "JudgeConfig", "evaluate_judge",
                     "evaluate_ground_truth_on_llm_unit_tests", "k_shot_acc_synthetic"}
            if "### TODO:" in code:
                lines = code.splitlines(keepends=True)
                for node in reversed(ast.parse(code).body):
                    if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name in names:
                        start = min([node.lineno] + [d.lineno for d in node.decorator_list])
                        lines[start-1:node.end_lineno] = [f"from study_answers import {node.name}\n"]
                code = "".join(lines)
            if i == 1:
                code += "\nfrom study_answers import LLMUnitTestGenerator\n"
            if i == 46:
                code = "if len(correct_idxs) < len(problems):\n" + "\n".join("    " + x for x in code.splitlines())
        else:
            for module_name in ("api_manager", "multi_lm_agent", "DeepResearchAgent"):
                code = code.replace(f"from cs329a_hw3.{module_name} import", "from study_answers import")
            if i == 6:
                code = code.replace("debug_mode=False", "debug_mode=True")
            if i == 30:
                code = code.replace(" / 100", "")
        cell["source"] = code.splitlines(keepends=True)
        cell["outputs"], cell["execution_count"] = [], None
    target = folder / f"hw{n}-study.ipynb"
    adapter = folder / "study_answers.py"
    if target.exists() or adapter.exists():
        raise FileExistsError("Use a fresh starter checkout for generated files")
    adapter.write_bytes(module.read_bytes())
    target.write_text(json.dumps(notebook, ensure_ascii=False, indent=1))
    print(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assignment", type=int, choices=PINS)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    prepare(args.assignment, args.folder)
