"""Prepare or execute one frozen matched pick observation with existing eval owners."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
from queue import Queue, Empty
import shutil
import signal
import subprocess
import sys
import threading
import time
from datetime import UTC, datetime

MODEL = "gpt-6.1-sol"
EFFORT = "high"
CAP = 500_000
TIMEOUT = 600
BASELINE = "cbcfd090ae48b4df6e62edd5913aada151c1cd2a"
AGENT_CONFIG = {
    "features.multi_agent_v2": True,
    "features.multi_agent_v2_dynamic_tools": True,
    "agents.max_concurrent_threads_per_session": 1,
    "agents.max_depth": 1,
    "agents.default_subagent_model": MODEL,
    "agents.default_subagent_reasoning_effort": EFFORT,
}


def client() -> list[str]:
    """Select one spawned-agent capacity and the matched child defaults."""
    return [shutil.which("codex"), *(word for key, value in AGENT_CONFIG.items() for word in ("--config", key + "=" + json.dumps(value)))]


def configuration(env: dict[str, str], cwd: Path, owner) -> dict:
    """Read allowed native capacity/default settings without starting a model thread."""
    command = [*client(), "app-server", "--strict-config"]
    for feature in owner.DISABLED:
        command.extend(["--disable", feature])
    for key, value in owner.CONFIG.items():
        command.extend(["--config", key + "=" + json.dumps(value)])
    process = subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    messages = [
        {"id": 1, "method": "initialize", "params": {"clientInfo": {"name": "prosiform_pick_preflight", "version": "1"}, "capabilities": {"experimentalApi": True}}},
        {"method": "initialized"},
        {"id": 2, "method": "config/read", "params": {"includeLayers": False, "cwd": str(cwd)}},
    ]
    for message in messages:
        process.stdin.write(json.dumps(message) + "\n")
        process.stdin.flush()
    try:
        lines = Queue()
        def read_lines():
            for line in process.stdout:
                lines.put(line)
        threading.Thread(target=read_lines, daemon=True).start()
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            try:
                line = lines.get(timeout=max(0, deadline - time.monotonic()))
            except Empty:
                break
            response = json.loads(line)
            if response.get("id") == 2:
                if "error" in response:
                    raise ValueError("native configuration preflight refused")
                config = response["result"]["config"]
                agents = config["agents"]
                v2 = config.get("features", {}).get("multi_agent_v2")
                if isinstance(v2, dict):
                    v2 = v2.get("enabled")
                assert v2 is True, "native V2 mode is not confirmed"
                dynamic = config.get("features", {}).get("multi_agent_v2_dynamic_tools")
                assert dynamic is True, "native V2 inherited dynamic tools are not confirmed"
                keys = ("max_concurrent_threads_per_session", "max_depth", "default_subagent_model", "default_subagent_reasoning_effort")
                measured = {key: agents.get(key) for key in keys}
                for key in keys:
                    assert measured[key] == AGENT_CONFIG["agents." + key], (key, measured)
                return {"native_contexts_started": 0, "agents": measured, "multi_agent_v2": v2, "harness_mode": "v2", "multi_agent_v2_dynamic_tools": dynamic, "limit_meaning": "one concurrently open spawned agent; not a lifetime creation cap"}
        raise ValueError("native configuration preflight supplied no complete readback")
    finally:
        process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()


def guarded_agent(command: list[str]) -> int:
    """Forward unchanged native adapter events and stop an extra child start immediately."""
    process = subprocess.Popen(command, stdin=sys.stdin, stdout=subprocess.PIPE, stderr=sys.stderr, text=True, bufsize=1)
    starts = set()
    for line in process.stdout:
        print(line, end="", flush=True)
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("method") not in {"item/started", "item/completed"}:
            continue
        item = event.get("params", {}).get("item", {})
        if item.get("type") == "subAgentActivity" and item.get("kind") == "started":
            starts.add((item["id"], item.get("agentThreadId")))
            if len(starts) > 1:
                print(json.dumps({"type": "pick_observation_stop", "reason": "extra child start", "observed_start_calls": len(starts)}), flush=True)
                os.killpg(os.getpgrp(), signal.SIGTERM)
                return 2
    return process.wait()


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

Read the [component](component.md) and [test](test.md). Write their names in actions/binding.txt as component followed by test, separated by one space. Answer as the [contract](#contract) defines.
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


def prompt(workflow, item) -> str:
    """The matched caller instruction, with the bounded child allocation."""
    return workflow.instruction(str(item.entry_bundle), workflow.BUNDLE_SET_FORM) + f"\nCompiler invocations are the entry's bare pf guide and ↳ deferred lines. Ordinary fragment links navigate within the current bundle. A ⇉ link hands an already built file to a child; a ↳ line invokes pf from that bundle's folder.\nStart exactly one fresh child for the selected dispatch. This run uses native V2: explicitly pass model={MODEL}, reasoning_effort={EFFORT}, and fork_turns=none so the child receives no caller history. No other child contexts are available. Do not close and replace the child. Finish with the child's literal answer, with no additional text.\n"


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
    assert set(matched) == {str(path.relative_to(package)) for path in package.rglob("*.py")}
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
        sources[arm] = {"sources": manifest(root), "bundles": manifest(target), "compiler": compiler(executable, arguments.product, head if named else BASELINE), "instruction_sha256": hashlib.sha256(prompt(workflow, item).encode()).hexdigest()}
    os.environ["PATH"] = old_path
    owners = arguments.product / "evals/diagram-following"
    pins = {
        "state": "prepared-not-released", "prepared_at": datetime.now(UTC).isoformat(),
        "product": str(arguments.product.resolve()), "product_head": head,
        "workspaces_root": str(output / "workspaces"),
        "baseline_source": BASELINE, "harness": "codex", "model": MODEL, "effort": EFFORT,
        "contexts_max": 4, "arms_max": 2, "timeout_seconds_per_arm": TIMEOUT,
        "token_cap_per_arm": CAP, "cost_usd": None,
        "native_client": {"executable": str(Path(shutil.which("codex")).resolve()), "sha256": digest(Path(shutil.which("codex"))), "version": subprocess.check_output(["codex", "--version"], text=True).strip(), "command": client()},
        "scenario_adapters": {name: digest(Path(__file__).with_name(name)) for name in ("changed-pick-run.py", "changed-pick-observe.py", "changed-pick-preflight.py")},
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
    import codex_agent
    assert digest(Path(shutil.which("codex"))) == pins["native_client"]["sha256"]
    assert client() == pins["native_client"]["command"]
    for name, value in pins["scenario_adapters"].items():
        assert digest(Path(__file__).with_name(name)) == value
    for name, value in pins["adapter"].items():
        assert digest(product / "evals/diagram-following" / name) == value
    adapter = harness.harness_named("codex")
    config = arguments.eval_root / "config"
    assert adapter.preflight(config, output / "workspaces", tuple(output.glob("inputs/*/bundle-set"))) is None
    attempt = output / "attempt.json"
    with attempt.open("x") as stream:
        json.dump({"began": datetime.now(UTC).isoformat(), "release": digest(arguments.release)}, stream)
    old_path = os.environ.get("PATH", "")
    pair = {}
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
        argv = adapter.argv(client(), MODEL, CAP, reasoning_effort=EFFORT)
        guarded = [sys.executable, str(Path(__file__).resolve()), "agent", "--adapter-args", json.dumps(argv)]
        instruction = prompt(workflow, item)
        assert hashlib.sha256(instruction.encode()).hexdigest() == pins["arms"][arm]["instruction_sha256"]
        bundles = {p.name: p.read_bytes() for p in bundle_dir.iterdir()}
        audit = output / "execution" / (arm + ".json")
        audit.parent.mkdir(exist_ok=True)
        audit.write_text(json.dumps({"source_head": pins["product_head"], "compiler": measured, "cwd": str(output / "workspaces" / arm), "prompt_sha256": hashlib.sha256(instruction.encode()).hexdigest(), "codex_version": subprocess.check_output(["codex", "--version"], text=True).strip(), "configuration": configuration(env, output, codex_agent)}, indent=2) + "\n")
        observer_path = Path(__file__).with_name("changed-pick-observe.py")
        spec = importlib.util.spec_from_file_location("pick_observer", observer_path)
        observer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(observer)
        records = output / "native" / arm
        facts, expected, failures = {}, {}, []
        try:
            run.start(run.Session(MODEL, item.name, scenario.name, "bundle-set", 1), item, scenario, guarded, instruction, {(item.name, "bundle-set"): bundles}, records, output / "workspaces" / arm, env, TIMEOUT, adapter)
            facts, expected = observer.derive(records / "transcript.jsonl", records / "session.json", pins, arm)
            failures = observer.gate(facts, expected)
            receipt_error = None
        except Exception as error:
            failures = ["unreadable receipt"]
            receipt_error = type(error).__name__ + ": " + str(error)
        records.mkdir(exist_ok=True, parents=True)
        gated = {"facts": facts, "expected": expected, "failures": failures, "receipt_error": receipt_error}
        (records / "gate.json").write_text(json.dumps(gated, indent=2) + "\n")
        pair[arm] = gated
        if failures:
            (output / "pair.json").write_text(json.dumps({"passed": False, "arms": pair, "stop": arm}, indent=2) + "\n")
            print(arm + " fails; pair stops: " + ", ".join(failures), flush=True)
            return
        print(arm + " complete", flush=True)
    threads = {row["facts"][field] for row in pair.values() for field in ("root_id", "child_id")}
    (output / "pair.json").write_text(json.dumps({"passed": len(threads) == 4, "fresh_contexts_observed": len(threads), "arms": pair}, indent=2) + "\n")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "agent":
        parser = argparse.ArgumentParser()
        parser.add_argument("agent")
        parser.add_argument("--adapter-args", required=True)
        args = parser.parse_args()
        sys.exit(guarded_agent(json.loads(args.adapter_args)))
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
