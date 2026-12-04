# The output budget, measured

This page records a historical measurement against the source revision named below, not a measurement of the current bundler or skill. The figures and diagnostic are retained as evidence; the re-taking commands use the current single-entry grammar, and a fresh run must record its own bundler revision and results.

The measurement used an `output-bytes` limit of 262,144 bytes. The proposal's specimen
was the closure of Plan Mode in the `work-planner` skill, 39 documents and 318,018 bytes
read whole.

**That bundling is refused by the default.** The complete bundle is **307,209 bytes**,
45,065 over the budget, and the run publishes nothing:

```text
E_RESOURCE_LIMIT: the run reached 262254 bytes of the complete bundle, which crosses the output-bytes budget of 262144
  remedy: restructure the sources, or raise --budget output-bytes
```

The bundle is 96.6% of the bytes its sources hold: the link-reference definitions it
removes and the destinations it shortens to one fragment cost more than the one
top-level heading per document it adds. A closure of this shape therefore bundles to
about what it reads, and the default admits roughly five sixths of it.

## The named budgets

[Invocation](../../invocation.md#budgets) lists the current budgets and defaults.
[Diagnostics](../running/diagnostics.md#budgets) explains a budget failure.

## The closure

It is this repository's own history. The proposal measured the `work-planner` skill at
[acac858](https://github.com/m2ux/prosiform/blob/acac85867ca963df00251e4cf00a4db11b14bf24/skills/work-planner/modes/plan-mode.md),
so the tree is recovered from a clone rather than fetched from elsewhere. The 39
documents are the skill's own 38 plus `skills/guidelines.md`, which
`skills/work-planner/guidelines.md` cites from the directory above. The run below is
therefore made from `skills/` so that every path it names sits under its working
directory.

## The tree as it stands

The skill was written for an agent that follows links by reading prose rules, so its
closure is the Markdown link graph it already carries. prosiform's closure is the same
graph, because a reference naming a Markdown document that declares `prosiform` is a
dependency and nothing else is. The measured commit predates the declaration, so the
re-taking below opens each of the 39 documents with `prosiform: {}`; that block is
frontmatter the bundle drops, and every other byte is measured as its author wrote it.

One more reference needs a hand. `skills/work-planner/guidelines.md` names
`SKILL.md#command-conventions`, a heading `SKILL.md` does not carry at that commit, and
a reference naming a heading its declaring target does not carry is refused with
`E_TARGET_NOT_FOUND`, so
the run publishes nothing. Pointing it at the document carries `SKILL.md`, and the
three documents reachable only through it, into the closure the proposal counted.

Left undeclared, `skills/guidelines.md` is a citation the bundle carries as text, and
the closure is 38 documents and **291,227 bytes** — still 29,083 over the budget.

## Re-taking it

From a clone of this repository, with `<build>` the command line of the build under
test:

```bash
mkdir -p /tmp/closure
git archive acac858 skills/work-planner skills/guidelines.md | tar -x -C /tmp/closure
sed -i 's|(SKILL.md#command-conventions)|(SKILL.md)|' /tmp/closure/skills/work-planner/guidelines.md
cd /tmp/closure/skills
find . -name '*.md' -print0 | xargs -0 perl -0pi -e 's/\A---\n/---\nprosiform: {}\n/ or s/\A/---\nprosiform: {}\n---\n/'
<build> work-planner/modes/plan-mode.md
<build> --budget output-bytes=1000000 work-planner/modes/plan-mode.md
```

The first run is refused. The run counts the bundle as it writes it and stops at the
first part that crosses the budget, so the refusal names the figure it had reached
there, 262,254, rather than the size of the complete bundle. The second run raises
`output-bytes` and publishes the bundle, and its size on disk, 307,209 bytes, is the
figure above.

## What the measurement settles

The default refuses a real closure of the kind the tool was built for. Whether to raise
it is a decision about what a calling agent can hold in one message, not about this
tree — but it is now taken against a number. A budget of 327,680 admits this bundling
with 5% of headroom, which is the order the default reaches to admit the material
prosiform exists to bundle.
