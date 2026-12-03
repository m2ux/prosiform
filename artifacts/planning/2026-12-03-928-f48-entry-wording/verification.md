# F48 Verification

Tested revision: `677f0dcb943c0174172f84bb334be77ec521a26d` on `f48-entry-wording`, cut from `main` at `cc91bb167a498819309cd7e76b2630c73b7af7c3`. The Python build reports `pf 0.39.0 (prosiform-markdown)`.

Every check ran in a checkout of the tested revision with nothing uncommitted.

## Avoided-Word Search

The search reads the tracked files under the four trees for each avoided word, in any case:

```bash
git grep -n -i -E "compilation|compiler|compiled|compiles|compiling" -- src fixtures example evals
```

- **At the tested revision.** It prints no line and exits 1, over 5,447 tracked files.
- **At the base.** It prints eleven lines, the places the [work item](f48.md) lists.
- **`re.compile` read apart.** A second reading takes every line holding `compil` in any case and removes each `re.compile` reference from it first. It finds no line at the tested revision either, so the only such text left under the four trees is the standard library's name.
- **The eleventh place.** `closure.compiled_pick` contains the text `re.compile`, so a search that drops `re.compile` lines by text drops it too. The issue's Problem lists ten places for that reason, and the docstring changes with them.

| Place at the base | Reads at the tested revision |
| --- | --- |
| `src/prosiform/cli.py`, the off-entry remedy | "select the preset on the run's entry" |
| `src/prosiform/cli.py`, `traverse` | "`entry_owned` identifies the run's entry context" |
| `src/prosiform/cli.py`, `refusals_of_picks` | "the pick placements `closure.bundled_pick` refuses" |
| `src/prosiform/metadata.py`, `Conversion` | "`run_entry` marks the run's entry in the current build context" |
| `fixtures/manifest.schema.json`, the bundle path | "the run-relative path the build writes" |
| `example/local-choice-groups/README.md`, the picking dispatch | "the bundled parent shows that group's choice lines" |
| `example/local-choice-groups/README.md`, the Later Entry links | "Their bundled links preserve the selectors" |
| `evals/diagram-following/README.md`, the run checks | "read with the build's grammar, entry and local-choice owners" |
| `evals/diagram-following/score.py`, the module docstring | "The build's local-choice owner resolves each pick" |
| `evals/diagram-following/workflow.py`, `_run_choices` | "through the build's entry, context and local-choice owners" |
| `evals/diagram-following/test_score.py`, one test name | `test_preset_listing_satisfies_no_bundle_or_guide_run` |

## Remedy Build Test

`test_a_stub_selected_off_the_entry_is_refused_with_its_remedy` in `src/tests/test_stub_presets.py` writes an entry whose link selects a stub its target declares, runs the build in process with `-d json`, and holds the one diagnostic reported: exit status 1, code `E_STUB_OFF_ENTRY`, the message "'stage.md' selects 'recorded' off the run's entry" and the remedy "select the preset on the run's entry".

```bash
cd src && uv run --frozen pytest tests/test_stub_presets.py -k off_the_entry
```

- **Before the remedy changed.** The test fails on its last assertion alone: the run reports "select the preset on the compilation entry".
- **At the tested revision.** 1 passed, and the module's 22 tests pass.
- **Why a build test.** A manifest declares a diagnostic's severity, code, message text, reference, source, chain and location, and no remedy, so no fixture reaches it.

## Required Checks

`make check` exits 0, with the build under test chosen as `checks.md` states under Choosing the Build Under Test:

```bash
export PROSIFORM_BUILD="uv run --project $PWD/src --frozen pf"
make check
```

The [whole output](make-check.log) is kept beside this file.

| Check | Result |
| --- | --- |
| `lock-check` | 24 packages resolved, the lockfile current |
| `lint` | All checks passed |
| `format-check` | 532 files already formatted |
| `typecheck` | No issues in 122 source files |
| `reachability` | 649 definitions, each reached |
| `test` | 2,319 passed |
| `harness` | 1,551 passed |
| `corpus` | 944 fixtures, 944 pass, 0 fail, 0 awaited, 0 unexpected pass |
| `smoke` | The installed wheel reports `pf 0.39.0 (prosiform-markdown)` from outside the repository |
| `layout` | 4 trees present |
| `tables` | 25 commands and 8 declarations, each declared and named |
| `links` | Every reference in 467 documents resolved, online |
| `vocabulary` | 49 contract terms defined, and no avoided term across 15 pages under `docs/` |
| `invocation` | 32 statements held to the build |
| `conformance` | 0 declarations naming no clause, 0 codes reported and undeclared |
| `independence` | 944 fixtures and the report name contract terms alone |
| `releases` | No release tag names the tested revision |

## Evaluation Harness

`make check` leaves the diagram-following evaluation's own tests out, and the change edits its scorer, its workflow and one of its test names, so `make eval-harness` ran at the tested revision too.

It exits 0 with 906 passed, and its [output](eval-harness.log) is kept beside this file.

It observes no criterion: it shows the renamed test is collected and the two edited docstrings leave the evaluation's apparatus as it was.

## Continuous Integration

The repository's `Checks` workflow ran `make check` on the tested revision for pull request [#929](https://github.com/m2ux/prosiform/pull/929) and [concluded success](https://github.com/m2ux/prosiform/actions/runs/47062671945/job/144101786521).

## Off-Entry Specimen

An entry whose link selects a preset its target declares, run with the build at the tested revision:

```text
E_STUB_OFF_ENTRY: 'stage.md' selects 'recorded' off the run's entry
  reference: stage.md
  resolved: stage.md
  chain: entry.md → stage.md
  remedy: select the preset on the run's entry
  location: entry.md:6:1
  related: stage.md:5:12: prosiform.recorded.subst is declared here
```

The run exits 1 and publishes nothing. With the target's stub line removed, the preset is run configuration: the run reports `E_INVALID_USAGE` with the same message and remedy, and exits 2.

## Review

The [agent review](agent-review.json) reads the whole diff from `main` to the tested revision and records no finding. The session that wrote the change wrote the review; no second agent read it.
