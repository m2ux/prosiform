# F58 Dispatch Hand-Over

[Hotfix #979](https://github.com/m2ux/prosiform/issues/979) · [Issue #983](https://github.com/m2ux/prosiform/issues/983) · [PR #982](https://github.com/m2ux/prosiform/pull/982)

The reviewed Prosiform head is [`ff66783e296c`](https://github.com/m2ux/prosiform/commit/ff66783e296c24fb656a5691efa382f6c91f4d16), against `main` at [`ad4d331cc54b`](https://github.com/m2ux/prosiform/commit/ad4d331cc54b7edd8d57df849fd4571cbc3cb630).

## Prosiform checks

`make check-all` passed with the branch's `pf`, covering the build tests, every corpus fixture, lint, formatting, type checking, documentation and conformance. The diagram-following eval's 938 tests passed.

- [Guide fixture](https://github.com/m2ux/prosiform/blob/ff66783e296c24fb656a5691efa382f6c91f4d16/fixtures/cli/informational-guide-response/manifest.toml) holds the guide's fixed hand-over line, `Follow <path>`.
- The restated fixtures hold the run-pf line naming its next heading in escaped text, with no link.
- [`hand-over.md`](https://github.com/m2ux/prosiform/blob/ff66783e296c24fb656a5691efa382f6c91f4d16/evals/diagram-following/hand-over.md) records the `hand-over` run on `claude-haiku-5-5`: 46 of 50 sessions passed, every failure triaged as a miss, and no session took `unstated_run` or `undispatched`.

## Review fixes

Five review passes over the pull request, then one over its merge with `main`.

- **Run records.** The run used an earlier build whose guide stated `Follow the bundle at <path>`; the README and runbook name that line. After #977 retired `⫽` and the `fork` form, both state the run as made in the forms it had then.
- **Stale wording.** A deferral fixture input and the guide fixture's description carried the earlier run-pf line and hand-over rule; both state the current ones.
- **Harness documentation.** A constant's docstring sat under another, and the `starts()` docstring placed the task-event reading one level too high and called a recorded flag unrecorded; each now states what the code does.
- **Eval documentation.** The README's dispatch checks state where a start the stream prints no message for takes its return.

## Arising issues

- [#985](https://github.com/m2ux/prosiform/issues/985): `deep-hop-runs` cannot pass on the `claude` harness, which records no commands below the session's own sub-agents.
- [#986](https://github.com/m2ux/prosiform/issues/986): the bundle-set instruction adds a trace rule to each hand-over, which the guide's fixed line forbids.
