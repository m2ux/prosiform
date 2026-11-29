# Scope Guide And Preset Inspection

> I20 E02 W04 · Created 2026-11-29

Document entry-owned profile substitution and expose its declared scope through preset inspection. The merged implementation supplies the contract; executable public examples make field-specific binding and independent harness/profile choices reviewable.

## Artifacts

| Artifact | What It Holds |
| --- | --- |
| [w04.md](w04.md) | Declared guide/listing work and observing checks |
| [todos.md](todos.md) | Delivery steps |
| [analysis.md](analysis.md) | Current source, boundaries and ownership |
| [change-list.md](change-list.md) | Applied scope adjustments and held work |
| [results.md](results.md) | Source-bound delivery evidence |
| [validation/actual-guide/source/child.md](validation/actual-guide/source/child.md) | Source-bound delivery evidence |
| [validation/actual-guide/source/entry-codex+production.bundles/child.bundle.md](validation/actual-guide/source/entry-codex+production.bundles/child.bundle.md) | Source-bound delivery evidence |
| [validation/actual-guide/source/entry-codex+production.bundles/entry-codex+production.bundle.md](validation/actual-guide/source/entry-codex+production.bundles/entry-codex+production.bundle.md) | Source-bound delivery evidence |
| [validation/actual-guide/source/entry.md](validation/actual-guide/source/entry.md) | Source-bound delivery evidence |
| [validation/actual-guide/source/harness-claude.md](validation/actual-guide/source/harness-claude.md) | Source-bound delivery evidence |
| [validation/actual-guide/source/harness-codex.md](validation/actual-guide/source/harness-codex.md) | Source-bound delivery evidence |
| [validation/actual-guide/source/harness.md](validation/actual-guide/source/harness.md) | Source-bound delivery evidence |
| [validation/actual-guide/source/profiles/fixture.md](validation/actual-guide/source/profiles/fixture.md) | Source-bound delivery evidence |
| [validation/actual-guide/source/profiles/production.md](validation/actual-guide/source/profiles/production.md) | Source-bound delivery evidence |
| [validation/actual-guide/source/shape-only.md](validation/actual-guide/source/shape-only.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/claude-fixture/child.bundle.md](validation/emitted/run-substitution-scope/claude-fixture/child.bundle.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/claude-fixture/entry-claude+fixture.bundle.md](validation/emitted/run-substitution-scope/claude-fixture/entry-claude+fixture.bundle.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/claude-production/child.bundle.md](validation/emitted/run-substitution-scope/claude-production/child.bundle.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/claude-production/entry-claude+production.bundle.md](validation/emitted/run-substitution-scope/claude-production/entry-claude+production.bundle.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/codex-fixture/child.bundle.md](validation/emitted/run-substitution-scope/codex-fixture/child.bundle.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/codex-fixture/entry-codex+fixture.bundle.md](validation/emitted/run-substitution-scope/codex-fixture/entry-codex+fixture.bundle.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/codex-production/child.bundle.md](validation/emitted/run-substitution-scope/codex-production/child.bundle.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/codex-production/entry-codex+production.bundle.md](validation/emitted/run-substitution-scope/codex-production/entry-codex+production.bundle.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/deferred-workflow-boundary/entry-fixture.bundle.md](validation/emitted/run-substitution-scope/deferred-workflow-boundary/entry-fixture.bundle.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/fresh-deferred-profile/later-production.bundle.md](validation/emitted/run-substitution-scope/fresh-deferred-profile/later-production.bundle.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/inactive-wrapper-workflow/child.bundle.md](validation/emitted/run-substitution-scope/inactive-wrapper-workflow/child.bundle.md) | Source-bound delivery evidence |
| [validation/emitted/run-substitution-scope/inactive-wrapper-workflow/entry-fixture.bundle.md](validation/emitted/run-substitution-scope/inactive-wrapper-workflow/entry-fixture.bundle.md) | Source-bound delivery evidence |
| [validation/literal-guide.json](validation/literal-guide.json) | Source-bound delivery evidence |
| [validation/observations-080c89a.json](validation/observations-080c89a.json) | Source-bound delivery evidence |
| [validation/observations.json](validation/observations.json) | Source-bound delivery evidence |
| [validation/original-guide-mismatch/child.bundle.md](validation/original-guide-mismatch/child.bundle.md) | Source-bound delivery evidence |
| [validation/original-guide-mismatch/entry-codex+production.bundle.md](validation/original-guide-mismatch/entry-codex+production.bundle.md) | Source-bound delivery evidence |
| [validation/pf-e02-w04-review-example.py](validation/pf-e02-w04-review-example.py) | Source-bound delivery evidence |
| [validation/pf-w04-checks-1.log](validation/pf-w04-checks-1.log) | Source-bound delivery evidence |
| [validation/pf-w04-delta-guards.log](validation/pf-w04-delta-guards.log) | Source-bound delivery evidence |
| [validation/pf-w04-evidence.py](validation/pf-w04-evidence.py) | Source-bound delivery evidence |
| [validation/pf-w04-focused-1.log](validation/pf-w04-focused-1.log) | Source-bound delivery evidence |
| [validation/pf-w04-make-check-1.log](validation/pf-w04-make-check-1.log) | Source-bound delivery evidence |
| [validation/pf-w04-make-check-e6d48ca-success.log](validation/pf-w04-make-check-e6d48ca-success.log) | Source-bound delivery evidence |
| [validation/pf-w04-make-check-final.log](validation/pf-w04-make-check-final.log) | Source-bound delivery evidence |
| [validation/pf-w04-make-check-independence.log](validation/pf-w04-make-check-independence.log) | Source-bound delivery evidence |
| [validation/pf-w04-review-evidence-080c89a.json](validation/pf-w04-review-evidence-080c89a.json) | Source-bound delivery evidence |
| [validation/pf-w04-review-evidence-e6d48ca.json](validation/pf-w04-review-evidence-e6d48ca.json) | Source-bound delivery evidence |
| [validation/pf-w04-review-evidence.json](validation/pf-w04-review-evidence.json) | Source-bound delivery evidence |
| [validation/pf-w04-review-evidence.py](validation/pf-w04-review-evidence.py) | Source-bound delivery evidence |
| [validation/pf-w04-review-inspection-080c89a.json](validation/pf-w04-review-inspection-080c89a.json) | Source-bound delivery evidence |
| [validation/pf-w04-review-inspection-e6d48ca.json](validation/pf-w04-review-inspection-e6d48ca.json) | Source-bound delivery evidence |
| [validation/pf-w04-review-inspection.json](validation/pf-w04-review-inspection.json) | Source-bound delivery evidence |
| [validation/pf-w04-review-proof.py](validation/pf-w04-review-proof.py) | Source-bound delivery evidence |
| [validation/source-080c89a982f69cebffd0018727e3904ffe4ca267.json](validation/source-080c89a982f69cebffd0018727e3904ffe4ca267.json) | Source-bound delivery evidence |
| [validation/source-54f9ef65f8a4a007faf552a4047ca165d30d92a8.json](validation/source-54f9ef65f8a4a007faf552a4047ca165d30d92a8.json) | Source-bound delivery evidence |
| [validation/source-before.json](validation/source-before.json) | Source-bound delivery evidence |
| [validation/source-e6d48ca506ece69dd2e51e924d5cf4b9e84cb752.json](validation/source-e6d48ca506ece69dd2e51e924d5cf4b9e84cb752.json) | Source-bound delivery evidence |
| [validation/source-stability.json](validation/source-stability.json) | Source-bound delivery evidence |
| [agent-review.json](agent-review.json) | Independent review at the exact task and base heads |
| [delivery/pf-w04-ci-watch.log](delivery/pf-w04-ci-watch.log) | Confirmed delivery evidence |
| [delivery/pf-w04-head-checks.json](delivery/pf-w04-head-checks.json) | Confirmed delivery evidence |
| [delivery/pf-w04-head-status.json](delivery/pf-w04-head-status.json) | Confirmed delivery evidence |
| [delivery/pf-w04-links.json](delivery/pf-w04-links.json) | Confirmed delivery evidence |
| [delivery/pf-w04-merge-response.json](delivery/pf-w04-merge-response.json) | Confirmed delivery evidence |
| [delivery/pf-w04-pr-before-merge.json](delivery/pf-w04-pr-before-merge.json) | Confirmed delivery evidence |
| [delivery/pf-w04-pr-merged.json](delivery/pf-w04-pr-merged.json) | Confirmed delivery evidence |
| [delivery/pf-w04-reviews.json](delivery/pf-w04-reviews.json) | Confirmed delivery evidence |
| [delivery/pf-w04-target-protection.json](delivery/pf-w04-target-protection.json) | Confirmed delivery evidence |
| [delivery/pf-w04-target-protection.stderr](delivery/pf-w04-target-protection.stderr) | Confirmed delivery evidence |
| [delivery/pf-w04-target-rules.json](delivery/pf-w04-target-rules.json) | Confirmed delivery evidence |
| [handoff.md](handoff.md) | Confirmed delivery evidence |

## Links

- [Epic](https://github.com/m2ux/prosiform/issues/894)
- [Epic draft](https://github.com/m2ux/prosiform/pull/901)
- [Merged implementation](https://github.com/m2ux/prosiform/pull/900)

- [Task PR](https://github.com/m2ux/prosiform/pull/902)
