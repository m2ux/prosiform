"""Evaluate same-agent bundle navigation from prose and Mermaid workflow entries."""

import argparse
import json
import os
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory, mkdtemp

from harness import Codex
from run import converse

FRONTMATTER = "---\nprosiform: {}\n---\n"
STAGE = "stages/prepare.md"
RECEIPT = Path("receipt.txt")
ENTRIES = {
    "prose": f"Complete the [→ Prepare receipt]({STAGE}) stage.",
    "graph": f'''Follow the workflow from Start to Finish.

```mermaid
flowchart LR
    Start --> Stage["→ Prepare receipt"] --> Finish
    click Stage href "{STAGE}"
```''',
}


def compile_bundles(
    pf: Path, records: Path, form: str, receipt: str
) -> tuple[str, str]:
    """Build the separate bundles and verify the entry links to the receipt stage."""
    source = records / "source"
    (source / STAGE).parent.mkdir(parents=True)
    (source / "workflow.md").write_text(f"{FRONTMATTER}# Workflow\n\n{ENTRIES[form]}\n")
    (source / STAGE).write_text(
        f"{FRONTMATTER}# Prepare receipt\n\n"
        f"Write a single line containing `{receipt}` "
        "to `receipt.txt` in the workspace.\n"
    )
    output = records / "bundles"
    compiled = subprocess.run(
        [str(pf), "-d", "json", "-o", str(output), "workflow.md"],
        cwd=source,
        capture_output=True,
        text=True,
        check=False,
    )
    (records / "compile.stdout").write_text(compiled.stdout)
    (records / "compile.stderr").write_text(compiled.stderr)
    if compiled.returncode:
        raise RuntimeError(f"pf failed for {form}; see {records / 'compile.stderr'}")

    (entry,) = output.rglob("workflow.bundle.md")
    (stage,) = output.rglob("prepare.bundle.md")
    href = stage.relative_to(entry.parent).as_posix()
    reference = (
        f"[Prepare receipt]({href})"
        if form == "prose"
        else f'click Stage href "{href}"'
    )
    entry_body = entry.read_text()
    if reference not in entry_body or "→ Prepare receipt" in entry_body:
        raise RuntimeError(f"{entry} does not carry the plain stage link")
    if receipt in entry_body or receipt not in stage.read_text():
        raise RuntimeError(f"{stage} does not exclusively hold the receipt instruction")
    return entry.relative_to(output).as_posix(), stage.relative_to(output).as_posix()


def session(
    args: argparse.Namespace, records: Path, form: str, repetition: int
) -> bool:
    """Measure one fresh native thread opening and executing one linked bundle."""
    records = records / form / str(repetition)
    expected = f"receipt-{token_hex(6)}\n"
    entry, stage = compile_bundles(args.pf, records, form, expected.rstrip("\n"))
    if args.compile_only:
        print(f"{form}/{repetition} compiled", flush=True)
        return True

    harness = Codex()
    argv = harness.argv(
        [args.codex],
        args.model,
        args.session_budget_tokens,
        reasoning_effort=args.reasoning_effort,
    )
    env = harness.environment(args.eval_root / "config", dict(os.environ))
    env["PATH"] = f"{args.pf.parent}{os.pathsep}{env.get('PATH', '')}"
    with TemporaryDirectory(prefix="f52-session-", dir=args.eval_root) as temporary:
        workspace = Path(temporary) / "workspace"
        shutil.copytree(records / "bundles", workspace)
        transcript = records / "transcript.jsonl"
        with transcript.open("wb") as stream:
            status, stderr = converse(
                argv,
                workspace,
                env,
                f"Follow the workflow in `{entry}` to completion.",
                stream,
                args.session_timeout_seconds,
            )
        receipt = workspace / RECEIPT
        if receipt.is_file():
            shutil.copyfile(receipt, records / RECEIPT)
        reads = [(workspace / path).resolve() for path in harness.reads(transcript)]
        opened = workspace / entry in reads and workspace / stage in reads
        followed = opened and reads.index(workspace / entry) < reads.index(
            workspace / stage
        )
        executed = receipt.is_file() and receipt.read_text() == expected

    result = harness.result(transcript)
    usage = result.get("usage") if result is not None else None
    checks = {
        "completed": (
            status == 0
            and result is not None
            and result.get("is_error") is False
            and result.get("result") != "The session reached its token cap."
        ),
        "followed_link": followed,
        "executed_stage": executed,
        "same_agent": (
            isinstance(usage, dict)
            and usage.get("threads") == 1
            and not harness.starts(transcript)
        ),
        "opened_generated_bundle_directly": set(harness.commands(transcript)) <= {"pf"},
    }
    passed = all(checks.values())
    record = {
        "form": form,
        "repetition": repetition,
        "model": args.model,
        "reasoning_effort": args.reasoning_effort,
        "entry": entry,
        "stage": stage,
        "expected_receipt": expected,
        "exit_status": status,
        "passed": passed,
        "checks": checks,
        "result": result,
    }
    (records / "session.json").write_text(json.dumps(record, indent=2) + "\n")
    (records / "stderr.log").write_bytes(stderr)
    print(f"{form}/{repetition} {'passed' if passed else 'failed'}", flush=True)
    return passed


def main() -> int:
    """Run both forms with a fixed per-session cap and preserve their evidence."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pf", type=Path, required=True, help="the local pf build")
    parser.add_argument("--eval-root", type=Path, required=True)
    parser.add_argument("--codex", default="codex")
    parser.add_argument("--model", default="gpt-6.1-sol")
    parser.add_argument("--reasoning-effort", default="medium")
    parser.add_argument("--repetitions", type=int, default=3)
    parser.add_argument("--session-budget-tokens", type=int, default=60000)
    parser.add_argument("--session-timeout-seconds", type=int, default=180)
    parser.add_argument("--compile-only", action="store_true")
    args = parser.parse_args()
    if (
        min(args.repetitions, args.session_budget_tokens, args.session_timeout_seconds)
        < 1
    ):
        parser.error("repetitions, token cap and timeout must be positive")
    args.pf = args.pf.absolute()
    if args.pf.name != "pf" or not args.pf.is_file():
        parser.error("--pf must name the local pf executable")
    args.eval_root = args.eval_root.resolve()
    if not args.compile_only:
        fault = Codex().preflight(args.eval_root / "config", args.eval_root, ())
        if fault:
            parser.error(fault)
    args.eval_root.mkdir(parents=True, exist_ok=True)
    records = Path(mkdtemp(prefix="f52-links-", dir=args.eval_root))
    print(f"Evidence in {records}", flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [
            pool.submit(session, args, records, form, repetition)
            for repetition in range(1, args.repetitions + 1)
            for form in ENTRIES
        ]
        outcomes = [future.result() for future in futures]
    return 0 if all(outcomes) else 1


if __name__ == "__main__":
    raise SystemExit(main())
