"""CPU time of pf builds over a workflow dispatching steps over one shared closure.

    python benchmark.py REPEAT NAME=SRC [NAME=SRC ...]

Each SRC is a directory holding a build's `prosiform` package, such as a
checkout's `src`. Run it with a Python that has the build's dependencies,
for example `uv run --project <checkout>/src --frozen python benchmark.py
3 main=<main>/src branch=<branch>/src`.

For each build the workflow is generated afresh and built REPEAT times in
two modes, each in a process of its own: `picks` names one alternative of
each of the entry's two choice groups, and `menu` names none, so the run
builds a trial graph for each pick combination and stops for entry
choices. The least CPU time of each build and mode is printed, with the
exit status and the folder holding the run's output and diagnostics, so
two builds' outputs can be compared with `diff -r`.

The workflow's entry dispatches STEPS steps. Every step reads one shared
closure: a rules document opening WIDTH chains over TOPICS topic
documents, each topic carrying three sections.
"""

import io
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

STEPS = 12
TOPICS = 12
WIDTH = 3
GROUPS = {"harness": ("claude", "codex"), "profile": ("fixture", "production")}
PARAGRAPH = (
    "Read each finding against the record, note where it departs from the "
    "rule, and keep the evidence beside the note so a reviewer can check it."
)
ENTRY = '[Workflow](workflow.md "?harness, ?profile")'


def declared(body: str, presets: str = " {}") -> str:
    return f"---\nprosiform:{presets}\n---\n{body}"


def tree(root: Path) -> None:
    presets = "".join(
        f"\n  {name}:\n    choice: {{group: {group}, states: The run uses {name}.}}\n"
        f"    subst: {{scope: run, pairs: [{{{group}.md: {group}-{name}.md}}]}}"
        for group, names in GROUPS.items()
        for name in names
    )
    steps = "".join(f"- [⇉ Step {n}](steps/step-{n:02}.md)\n" for n in range(1, STEPS + 1))
    (root / "steps").mkdir()
    (root / "shared").mkdir()
    (root / "workflow.md").write_text(
        declared(
            "# Workflow\n\nRead the [harness](harness.md) and the "
            f"[profile](profile.md).\n\n## Steps\n\n{steps}",
            presets,
        )
    )
    for group, names in GROUPS.items():
        (root / f"{group}.md").write_text(declared(f"# {group.title()}\n\nUnset.\n"))
        for name in names:
            (root / f"{group}-{name}.md").write_text(
                declared(f"# {group.title()}\n\nThe {name} {group}.\n")
            )
    for n in range(1, STEPS + 1):
        (root / "steps" / f"step-{n:02}.md").write_text(
            declared(
                f"# Step {n}\n\nApply the [rules](../shared/rules.md) under the "
                "[harness](../harness.md) and the [profile](../profile.md).\n\n"
                f"## Procedure\n\n{PARAGRAPH}\n\n## Output\n\n{PARAGRAPH}\n"
            )
        )
    # Chains of WIDTH keep every topic within the default expansion depth.
    starts = "".join(f"- [Topic {k}](topic-{k:02}.md)\n" for k in range(1, WIDTH + 1))
    (root / "shared" / "rules.md").write_text(
        declared(f"# Rules\n\n{starts}\n{PARAGRAPH}\n")
    )
    for k in range(1, TOPICS + 1):
        onward = (
            f"Continue with [topic {k + WIDTH}](topic-{k + WIDTH:02}.md)."
            if k + WIDTH <= TOPICS
            else "This is the last topic of its chain."
        )
        sections = "".join(
            f"## Part {k}.{part}\n\n{PARAGRAPH}\n\n{PARAGRAPH}\n\n" for part in range(1, 4)
        )
        (root / "shared" / f"topic-{k:02}.md").write_text(
            declared(f"# Topic {k}\n\n{onward}\n\n{sections}")
        )


def run(src: str, mode: str) -> None:
    """Build the workflow once with the build at `src`, printing its figures."""
    sys.path.insert(0, src)
    from prosiform.cli import main

    root = Path(tempfile.mkdtemp(prefix="pf-benchmark-"))
    tree(root)
    picks = ["--pick", "claude", "--pick", "fixture"] if mode == "picks" else []
    os.chdir(root)
    stderr = io.StringIO()
    start = time.process_time()
    status = main(
        ["-d", "json", "--ledger", "-o", "output", *picks, ENTRY], io.StringIO(), stderr
    )
    spent = time.process_time() - start
    (root / "output").mkdir(exist_ok=True)
    (root / "output" / "diagnostics.jsonl").write_text(stderr.getvalue())
    print(f"exit {status}\ncpu {spent:.3f}\noutput {root / 'output'}")


def compare(repeat: int, builds: list[tuple[str, str]]) -> None:
    for mode in ("picks", "menu"):
        for name, src in builds:
            times, fields = [], {}
            for _ in range(repeat):
                printed = subprocess.run(
                    [sys.executable, "-B", __file__, "--run", src, mode],
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout
                fields = dict(line.split(" ", 1) for line in printed.splitlines())
                times.append(float(fields["cpu"]))
            print(
                f"{mode:5} {name:8} exit {fields['exit']} cpu {min(times):.2f} s "
                f"(runs {', '.join(f'{one:.2f}' for one in times)}) {fields['output']}"
            )


if sys.argv[1] == "--run":
    run(sys.argv[2], sys.argv[3])
else:
    compare(int(sys.argv[1]), [tuple(one.split("=", 1)) for one in sys.argv[2:]])
