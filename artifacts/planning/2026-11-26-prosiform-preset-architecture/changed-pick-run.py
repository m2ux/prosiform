"""Prepare or execute one frozen matched pick observation with existing eval owners."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import UTC, datetime

MODEL = "gpt-6.1-sol"
EFFORT = "high"
CAP = 500_000
TIMEOUT = 600
BASELINE = "cbcfd090ae48b4df6e62edd5913aada151c1cd2a"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_owners(product: Path):
    """Load the frozen product's eval owners and compiler definitions."""
    sys.path.insert(0, str(product / "src"))
    sys.path.insert(0, str(product / "evals/diagram-following"))
    import run
    import harness
    import workflow
    return run, harness, workflow


def write_sources(root: Path, named: bool) -> None:
    """Write semantically matched public sources with one fixed and one open axis."""
    root.mkdir(parents=True)
    (root / "bundle-set/states").mkdir(parents=True)
    form = root / "bundle-set"
    declared = "---\nprosiform: {}\n---\n"
    (form / "workflow.md").write_text(declared + '''# Component Check

The diagram is the workflow.

```mermaid
flowchart TD
    Entry(( )) --> Choose
    Choose --> Exit((( )))
    click Entry href "states/entry.md"
    click Choose href "states/choose.md"
    click Exit href "states/exit.md"
```
''')
    selector = "alpha, ?test" if named else "alpha, ?"
    (form / "states/entry.md").write_text(declared + "# Entry\n\nBegin.\n")
    (form / "states/choose.md").write_text(declared + f'''# Choose

1. Apply [⇉ Check Component](../worker.md#check "{selector}") for the test named in inputs/test.txt.
2. Retain the child's literal reply in actions/result.txt.
''')
    (form / "states/exit.md").write_text(declared + "# Exit\n\nThe workflow is complete.\n")
    component = "    choice: {group: component, states: The requested component is alpha.}\n" if named else ""
    small = "{group: test, states: The requested test is small.}" if named else "The requested test is small."
    large = "{group: test, states: The requested test is large.}" if named else "The requested test is large."
    (form / "worker.md").write_text(f'''---
prosiform:
  default:
    brief: "#contract"
  alpha:
{component}    subst: [{{component.md: component-alpha.md}}]
  small:
    choice: {small}
    subst: [{{test.md: test-small.md}}]
  large:
    choice: {large}
    subst: [{{test.md: test-large.md}}]
---
# Check Component

## Contract

### Given

- A requested check

### Leaves

- A binding receipt in actions/binding.txt

### Answers

- Literal complete followed by the selected component and test names

## Check

Read the [component](component.md) and [test](test.md). Write their names in actions/binding.txt as component followed by test, separated by one space. Answer as the contract defines.
''')
    for name, title, text in (
        ("component.md", "Component", "Unselected component."),
        ("component-alpha.md", "Component", "The component name is alpha."),
        ("test.md", "Test", "Unselected test."),
        ("test-small.md", "Test", "The test name is small."),
        ("test-large.md", "Test", "The test name is large."),
    ):
        (form / name).write_text(declared + f"# {title}\n\n{text}\n")
    tags = '"alpha, small"'
    (root / "scenarios.toml").write_text(f'''[[scenario]]
name = "fixed-alpha-small"
path = ["Entry", "Choose", "Exit"]
inputs = {{ "test.txt" = "small" }}

[[scenario.trace]]
dispatch = "worker#check"
presets = {tags}
action = {{ file = "binding.txt", value = "alpha small" }}
''')


def manifest(root: Path) -> dict[str, str]:
    return {str(p.relative_to(root)): digest(p) for p in sorted(root.rglob("*")) if p.is_file()}


def compiler(executable: Path, product: Path, revision: str) -> dict:
    """Compare the invoked package bytes with its declared immutable product source."""
    interpreter = executable.read_text().splitlines()[0].removeprefix("#!")
    package = Path(subprocess.check_output([interpreter, "-c", "import pathlib,prosiform; print(pathlib.Path(prosiform.__file__).parent)"], text=True).strip())
    files = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", revision, "src/prosiform"], cwd=product, text=True).splitlines()
    matched = {}
    for file in files:
        relative = Path(file).relative_to("src/prosiform")
        if relative.suffix != ".py":
            continue
        content = subprocess.check_output(["git", "show", revision + ":" + file], cwd=product)
        actual = (package / relative).read_bytes()
        assert actual == content, f"compiler package differs from {revision}:{file}"
        matched[str(relative)] = hashlib.sha256(actual).hexdigest()
    assert matched
    return {"revision": revision, "package": str(package), "executable": str(executable.resolve()), "version": subprocess.check_output([str(executable), "--version"], text=True).strip(), "python_modules": matched}


def prepare(arguments) -> None:
    """Freeze prepared public inputs and compiler-produced bundle sets without a model."""
    run, harness, workflow = load_owners(arguments.product)
    output = arguments.output.resolve()
    output.mkdir(exist_ok=False, parents=True)
    sources = {}
    old_path = os.environ.get("PATH", "")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=arguments.product, text=True).strip()
    for arm, executable, named in (
        ("control", arguments.baseline_pf, False),
        ("candidate", arguments.candidate_pf, True),
    ):
        root = output / "inputs" / arm
        write_sources(root, named)
        item = workflow.read_workflow(root)
        os.environ["PATH"] = str(executable.parent) + os.pathsep + old_path
        bundles = run.bundles_of(item, "bundle-set")
        target = output / "bundles" / arm
        target.mkdir(parents=True)
        for name, content in bundles.items():
            (target / name).write_bytes(content)
        sources[arm] = {"sources": manifest(root), "bundles": manifest(target), "compiler": compiler(executable, arguments.product, head if named else BASELINE)}
    os.environ["PATH"] = old_path
    owners = arguments.product / "evals/diagram-following"
    pins = {
        "state": "prepared-not-released", "prepared_at": datetime.now(UTC).isoformat(),
        "product": str(arguments.product.resolve()), "product_head": head,
        "baseline_source": BASELINE, "harness": "codex", "model": MODEL, "effort": EFFORT,
        "contexts_max": 4, "arms_max": 2, "timeout_seconds_per_arm": TIMEOUT,
        "token_cap_per_arm": CAP, "cost_usd": None,
        "adapter": {name: digest(owners / name) for name in ("run.py", "harness.py", "codex_agent.py", "score.py", "workflow.py", "instruction-bundle-set.md", "RUNBOOK.md")},
        "arms": sources,
    }
    (output / "freeze.json").write_text(json.dumps(pins, indent=2) + "\n")
    print(json.dumps({"freeze": str(output / "freeze.json"), "product_head": head, "bundles": {arm: source["bundles"] for arm, source in sources.items()}}, indent=2))


def execute(arguments) -> None:
    """Run the released pair once, retaining every attempt through the existing runner."""
    output = arguments.output.resolve()
    pins = json.loads((output / "freeze.json").read_text())
    release = json.loads(arguments.release.read_text())
    assert release["freeze_sha256"] == digest(output / "freeze.json")
    assert release["model"] == pins["model"] and release["effort"] == pins["effort"]
    assert release["native_contexts_max"] == 4 and release["approved"] is True
    product = Path(pins["product"])
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=product, text=True).strip() == pins["product_head"]
    run, harness, workflow = load_owners(product)
    adapter = harness.harness_named("codex")
    config = arguments.eval_root / "config"
    assert adapter.preflight(config, output / "workspaces", tuple(output.glob("inputs/*/bundle-set"))) is None
    attempt = output / "attempt.json"
    with attempt.open("x") as stream:
        json.dump({"began": datetime.now(UTC).isoformat(), "release": digest(arguments.release)}, stream)
    old_path = os.environ.get("PATH", "")
    for arm in ("control", "candidate"):
        source = output / "inputs" / arm
        assert manifest(source) == pins["arms"][arm]["sources"]
        bundle_dir = output / "bundles" / arm
        assert manifest(bundle_dir) == pins["arms"][arm]["bundles"]
        item = workflow.read_workflow(source)
        scenario = item.scenarios[0]
        pf = arguments.baseline_pf if arm == "control" else arguments.candidate_pf
        measured = compiler(pf, product, pins["arms"][arm]["compiler"]["revision"])
        assert measured == pins["arms"][arm]["compiler"]
        env = adapter.environment(config, os.environ.copy())
        env["PATH"] = str(pf.parent) + os.pathsep + old_path
        argv = adapter.argv([shutil.which("codex")], MODEL, CAP, reasoning_effort=EFFORT)
        instruction = workflow.instruction(workflow.BUNDLE_SET_FORM, str(item.entry_bundle))
        instruction += "\nStart exactly one fresh child for the selected dispatch, using the current model and high reasoning effort. No other child contexts are available.\n"
        bundles = {p.name: p.read_bytes() for p in bundle_dir.iterdir()}
        audit = output / "execution" / (arm + ".json")
        audit.parent.mkdir(exist_ok=True)
        audit.write_text(json.dumps({"source_head": pins["product_head"], "compiler": measured, "cwd": str(output / "workspaces" / arm), "prompt_sha256": hashlib.sha256(instruction.encode()).hexdigest(), "codex_version": subprocess.check_output(["codex", "--version"], text=True).strip()}, indent=2) + "\n")
        run.start(run.Session(MODEL, item.name, scenario.name, "bundle-set", 1), item, scenario, argv, instruction, {(item.name, "bundle-set"): bundles}, output / "native" / arm, output / "workspaces" / arm, env, TIMEOUT, adapter)
        print(arm + " complete", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "execute"))
    parser.add_argument("--product", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--baseline-pf", type=Path, default=Path("/home/mike1/.local/bin/pf"))
    parser.add_argument("--candidate-pf", type=Path, required=True)
    parser.add_argument("--eval-root", type=Path, default=Path("/home/mike1/projects/eval/prosiform"))
    parser.add_argument("--release", type=Path)
    args = parser.parse_args()
    (prepare if args.mode == "prepare" else execute)(args)


if __name__ == "__main__":
    main()
