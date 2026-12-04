# [F47] Documentation Structure: Verification

> Tested 2026-12-03 at `f47-documentation-structure` [`363408c6c`](https://github.com/m2ux/prosiform/tree/363408c6c406af1d13a9dffc45e19e34bd029356), against `main` at `cc91bb167`. The build under test is the checkout's own: `PROSIFORM_BUILD="uv run --project <checkout>/src --frozen pf"`, version 0.39.0.

The [current acceptance verification](acceptance-verification.md) records the checks on the revised pull request.

## T1 Page Map

`git ls-files docs` lists 27 Markdown pages, each at the path the page map in [Structure](structure.md#page-map) gives it, and the twelve files of `docs/images/` as they stood.

```text
docs/README.md
docs/concepts.md
docs/getting-started.md
docs/glossary.md
docs/internals/architecture.md
docs/internals/destinations.md
docs/internals/selection.md
docs/internals/validation.md
docs/maintaining/diagram-renderer.md
docs/maintaining/output-budget.md
docs/maintaining/versioning.md
docs/running/bundles.md
docs/running/diagnostics.md
docs/running/ledger.md
docs/writing/briefs.md
docs/writing/choices.md
docs/writing/composition.md
docs/writing/diagram-links.md
docs/writing/dispatch.md
docs/writing/frontmatter.md
docs/writing/hierarchy.md
docs/writing/models.md
docs/writing/operators.md
docs/writing/presets.md
docs/writing/references.md
docs/writing/sources.md
docs/writing/substitution.md
```

Observes AC1. Result: holds.

## T2 Links

`make links`, inside `make check`:

```text
link check: every reference in 479 document(s) resolved
```

Observes AC2. Result: holds.

## T3 Prose Limits

`make prose`, inside `make check`:

```text
prose check: 1505 paragraph(s) of prose across 28 page(s), no sentence over 40 words and no paragraph over 120; every glossary definition holds at most 2 sentences, every link to the contract design names one revision, and every page under docs/ is reachable from docs/README.md
```

`checks/tests/test_prose.py` passes its 17 cases. They show the check failing on a sentence of 41 words, a paragraph of 121, a definition of three sentences, a second design revision and a page no link reaches, and passing at each limit.

Observes AC3, AC4, AC5, AC6 and AC7. Result: holds.

- **How the check counts.** A link counts as its text, a code span's full stop ends no sentence, and a heading, a table cell, a code block, a caption and a paragraph of images alone are no prose. `checks/prose.py` states each rule.
- **Scope of the design revision.** The check reads every page under `docs/`, `invocation.md` and `README.md`. `fixtures/README.md` links the design at `c394f23` three times and `example/build-ledger/README.md` at the pinned revision once; neither is among the pages the baseline measured, and neither is read.

## T4 One Owner per Rule

[Markers](markers.md) lists a marker for each of the 15 owner-table rules with its search across `docs/` and `invocation.md`. Each marker stands on its owner alone. The file also records a reading of each page the rule stood on before, and the passages it leaves uncertain: glossary definitions, the concepts outline and `docs/maintaining/output-budget.md`, whose content is as it stood.

Observes AC8. Result: holds on the marker search the criterion names. The uncertain passages are listed for a reader to judge.

## T5 Drifted Statements

[Drifted](drifted.md) quotes, for each of the seven statements, the sentence standing on each page that states it and the fixture lines that settle it. All seven agree, and so do the three further corrections the plan names. `pf --out`, `stages_gather-the-facts`, `In Parallel Sub-Section` and `compilation` appear nowhere under `docs/`, in `invocation.md` or in `README.md`.

Observes AC9. Result: holds.

## T6 The Walk

[Walk](walk.md): a fresh agent given `docs/README.md` opened the map, Getting Started (rung 1) and Dispatch (rung 3), wrote a three-file skill carrying one dispatch, and bundled it at exit `0` into two bundles.

Observes AC10. Result: holds.

## T7 The Documentation Section

`AGENTS.md` carries `## Documentation` with `### Page template` (the nine parts in order), `### Writing limits` (the five `make prose` holds), `### Writing rules` and `### Owner rule`.

Observes AC11. Result: holds.

## T8 Every Check

`make check` exits `0` at `363408c6c`. Its tail:

```text
independence check: every shaped term of every fixture declaration and every report entry is one the contract names, none is a build word a section stating no behaviour marks, and no identity or description states an avoided term
uv run --project src --frozen python checks/releases.py
releases check: no release tag names HEAD
```

It ran 2,318 build tests and 1,568 harness tests, and the table check names 26 commands, `make prose` among them. `checks.md` states how the build under test is chosen under "Choosing the Build Under Test".

Observes AC12. Result: holds.

## T9 Glossary Rows

`docs/glossary.md` carries a row for each of the eight terms: declaration (line 16), bundle set (28), run-pf line (33), local choice group (44), brief (49), link entry (59), operator (62) and file heading (87). `make vocabulary` admits each: 49 marked terms, every definition carried by the contract.

Observes AC13. Result: holds.

## T10 The Guide Is Not Retold

[Guide search](guide-search.md) searches `docs/` and `invocation.md` for 77 phrases of the guide's rules. No sentence of the guide stands on a page. One passage is held for a decision:

- **`docs/writing/dispatch.md`, the hand-over figure.** The plan requires the figure, and it shows the agent handing the sub-agent a bundle's path.

`invocation.md` reads "A failed run publishes nothing, and reading the sources itself is unsupported." at the tested revision; the search file was taken at `4f5508fbd`, where a clause between those two statements stood close to the guide's exit-status line.

Observes AC14. Result: holds on the sentence search the criterion names, with the held figure open.

## Measurements

Counted by `checks/prose.py`'s own reading. [Baseline as counted](baseline-measured.md) re-takes the 17 pages at `cc91bb167`, and [after](after-measured.md) takes the 27 pages, `README.md` and `invocation.md` at `4f5508fbd`, ahead of 28 changed lines of wording. The plan's baseline, taken by another count, is beside them.

| Measure | Plan's baseline | Baseline as counted | After |
| --- | --- | --- | --- |
| Pages | 17 | 17 | 29 |
| Words | 32,160 | 32,160 | 50,347 |
| Paragraphs of prose | 542 | 527 | 1,521 |
| Paragraphs over 120 words | 21 | 21 | 0 |
| Longest paragraph | 498 | 486 | 84 |
| Sentences over 40 words | 53 | 47 | 0 |
| Longest sentence | 379 | 369 | 40 |
| Diagnostic codes in prose | 102 | 102 | 1 |
| Mermaid figures | 27 | 27 | 32 |
| Design revisions linked | 2 | 2 | 1 |

- **Words grew by 57%.** The template adds a refusal table, a contract list and an example to each page, and dense paragraphs became bullets with leads.
- **The one code in prose** is in `docs/maintaining/output-budget.md`, whose content is as it stood. The alt text of the `refused.svg` panel on `docs/running/diagnostics.md` names a code too; the count reads no image.
- **The longest sentence and paragraph** stand in `docs/maintaining/output-budget.md`.

## Figures

The eight added figures were each rendered with mermaid-cli 11.16.0. The three retired figures are gone from `docs/writing/dispatch.md`, `docs/internals/selection.md` and `docs/internals/destinations.md`.

## Rules Removed on Purpose

[Retention](retention.md) and [Retention, internals](retention-internals.md) trace each rule of the old pages to where it stands: no rule is missing.

- **The guide's restatements.** The 379-word summary in `invocation.md`, "The guide" section of the old Dispatch page, the glossary's guide entry beyond what the guide is, and each clause saying what an agent does on meeting a mark. The build prints these rules.
- **The five unrun example commands of `invocation.md`.** The tested block shows the same entry forms as commands a test runs.
- **The `make check` sentence of the old index.** `checks.md` states it.

## Review

[Agent review](agent-review.json) records four rounds by reviewers that did not write the change: the full diff, then each round of fixes alone. Five findings, three blocking, are fixed at the tested revision.
