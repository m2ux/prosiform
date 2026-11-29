# Bounded Profile Consumption Evidence

> I20 E02 W05 · Created 2026-11-29

The source-bound Read Board witness passes both public synthetic profiles on product 916ed6a55300d1cf7c2f1cde6e18a8508b0b5f85. [Report](../2026-11-26-prosiform-preset-architecture/scoped-substitution/observation-report.md), [aggregate accounting](summary.json), [passing native receipts](follow-up-readonly/result.json), [exact read-byte verification](follow-up-readonly/verification.json) and [follow-up source/root/child index](follow-up-readonly/README.md) provide the review path.

The [initial two pre-inference failures](result.json) and [frozen scorer result](frozen-scorer-result.json) remain distinct. The separately approved [readOnly protocol](follow-up-readonly/protocol.md) consumes exactly two further contexts. The task finishes at four creations and two inference turns, with no extra retry. Raw captures, identities and credentials stay outside public history.

## Principal Inputs

- [Original protocol](../2026-11-26-prosiform-preset-architecture/scoped-substitution/observation-protocol.md), [original freeze](freeze.json), [follow-up freeze](follow-up-readonly/freeze.json), [unchanged consumer prompt](consumer-prompt.txt).
- [Follow-up source](follow-up-readonly/source/entry.md), [consuming child source](follow-up-readonly/source/child.md), [four-way deterministic matrix](follow-up-readonly/matrix.json), [faithful layout proof](follow-up-readonly/layout-proof.json).
- Fixture: [root](follow-up-readonly/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md), [child](follow-up-readonly/entry-codex+fixture.bundles/child.bundle.md), [profile field](follow-up-readonly/source/profiles/fixture.md#board-number), [actual typed output](follow-up-readonly/results/fixture.json), [native projection](follow-up-readonly/fixture-projection.json).
- Production: [root](follow-up-readonly/entry-codex+production.bundles/entry-codex+production.bundle.md), [child](follow-up-readonly/entry-codex+production.bundles/child.bundle.md), [profile field](follow-up-readonly/source/profiles/production.md#board-number), [actual typed output](follow-up-readonly/results/production.json), [native projection](follow-up-readonly/production-projection.json).

## Artifacts

| Artifact | What It Holds |
| --- | --- |
| [analysis.md](analysis.md) | Source and observation boundary |
| [calibrate.py](calibrate.py) | Observation method, protocol, index or deterministic evidence |
| [calibration.json](calibration.json) | Observation method, protocol, index or deterministic evidence |
| [change-list.md](change-list.md) | Applied and held changes |
| [complete-evidence.py](complete-evidence.py) | Independent actual reply-byte, ordering, freshness and publication verification |
| [consumer-prompt.txt](consumer-prompt.txt) | Unchanged native consuming instruction |
| [failure-audit.py](failure-audit.py) | Separate audit of the initial pre-turn failures |
| [fixture-projection.json](fixture-projection.json) | Verified native projection or retained result |
| [follow-up-readonly/README.md](follow-up-readonly/README.md) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/calibrate.py](follow-up-readonly/calibrate.py) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/calibration.json](follow-up-readonly/calibration.json) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/claude-fixture.stderr](follow-up-readonly/claude-fixture.stderr) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/claude-production.stderr](follow-up-readonly/claude-production.stderr) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/codex-fixture.stderr](follow-up-readonly/codex-fixture.stderr) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/codex-production.stderr](follow-up-readonly/codex-production.stderr) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/entry-claude+fixture.bundles/child.bundle.md](follow-up-readonly/entry-claude+fixture.bundles/child.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md](follow-up-readonly/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-claude+production.bundles/child.bundle.md](follow-up-readonly/entry-claude+production.bundles/child.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-claude+production.bundles/entry-claude+production.bundle.md](follow-up-readonly/entry-claude+production.bundles/entry-claude+production.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-codex+fixture.bundles/child.bundle.md](follow-up-readonly/entry-codex+fixture.bundles/child.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](follow-up-readonly/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-codex+production.bundles/child.bundle.md](follow-up-readonly/entry-codex+production.bundles/child.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-codex+production.bundles/entry-codex+production.bundle.md](follow-up-readonly/entry-codex+production.bundles/entry-codex+production.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/fixture-projection.json](follow-up-readonly/fixture-projection.json) | Verified native projection or retained result |
| [follow-up-readonly/freeze.json](follow-up-readonly/freeze.json) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/layout-proof.json](follow-up-readonly/layout-proof.json) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/matrix.json](follow-up-readonly/matrix.json) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/observe.py](follow-up-readonly/observe.py) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/preflight.json](follow-up-readonly/preflight.json) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/prepare.py](follow-up-readonly/prepare.py) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/production-projection.json](follow-up-readonly/production-projection.json) | Verified native projection or retained result |
| [follow-up-readonly/protocol.md](follow-up-readonly/protocol.md) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/result.json](follow-up-readonly/result.json) | Verified native projection or retained result |
| [follow-up-readonly/results/fixture.json](follow-up-readonly/results/fixture.json) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/results/production.json](follow-up-readonly/results/production.json) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/score.py](follow-up-readonly/score.py) | Observation method, protocol, index or deterministic evidence |
| [follow-up-readonly/source/child.md](follow-up-readonly/source/child.md) | Public synthetic source |
| [follow-up-readonly/source/entry.md](follow-up-readonly/source/entry.md) | Public synthetic source |
| [follow-up-readonly/source/harness-claude.md](follow-up-readonly/source/harness-claude.md) | Public synthetic source |
| [follow-up-readonly/source/harness-codex.md](follow-up-readonly/source/harness-codex.md) | Public synthetic source |
| [follow-up-readonly/source/harness.md](follow-up-readonly/source/harness.md) | Public synthetic source |
| [follow-up-readonly/source/profiles/fixture.md](follow-up-readonly/source/profiles/fixture.md) | Public synthetic source |
| [follow-up-readonly/source/profiles/production.md](follow-up-readonly/source/profiles/production.md) | Public synthetic source |
| [follow-up-readonly/source/shape-only.md](follow-up-readonly/source/shape-only.md) | Public synthetic source |
| [follow-up-readonly/verification.json](follow-up-readonly/verification.json) | Verified native projection or retained result |
| [freeze.json](freeze.json) | Observation method, protocol, index or deterministic evidence |
| [frozen-fixture-projection.json](frozen-fixture-projection.json) | Verified native projection or retained result |
| [frozen-production-projection.json](frozen-production-projection.json) | Verified native projection or retained result |
| [frozen-scorer-result.json](frozen-scorer-result.json) | Observation method, protocol, index or deterministic evidence |
| [handoff.md](handoff.md) | Delivery boundaries and engineering ownership transfer |
| [matrix/claude-fixture/source/child.md](matrix/claude-fixture/source/child.md) | Public synthetic source |
| [matrix/claude-fixture/source/entry-claude+fixture.bundles/child.bundle.md](matrix/claude-fixture/source/entry-claude+fixture.bundles/child.bundle.md) | Actual compiled bundle |
| [matrix/claude-fixture/source/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md](matrix/claude-fixture/source/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md) | Actual compiled bundle |
| [matrix/claude-fixture/source/entry.md](matrix/claude-fixture/source/entry.md) | Public synthetic source |
| [matrix/claude-fixture/source/harness-claude.md](matrix/claude-fixture/source/harness-claude.md) | Public synthetic source |
| [matrix/claude-fixture/source/harness-codex.md](matrix/claude-fixture/source/harness-codex.md) | Public synthetic source |
| [matrix/claude-fixture/source/harness.md](matrix/claude-fixture/source/harness.md) | Public synthetic source |
| [matrix/claude-fixture/source/profiles/fixture.md](matrix/claude-fixture/source/profiles/fixture.md) | Public synthetic source |
| [matrix/claude-fixture/source/profiles/production.md](matrix/claude-fixture/source/profiles/production.md) | Public synthetic source |
| [matrix/claude-fixture/source/shape-only.md](matrix/claude-fixture/source/shape-only.md) | Public synthetic source |
| [matrix/claude-fixture.stderr](matrix/claude-fixture.stderr) | Observation method, protocol, index or deterministic evidence |
| [matrix/claude-production/source/child.md](matrix/claude-production/source/child.md) | Public synthetic source |
| [matrix/claude-production/source/entry-claude+production.bundles/child.bundle.md](matrix/claude-production/source/entry-claude+production.bundles/child.bundle.md) | Actual compiled bundle |
| [matrix/claude-production/source/entry-claude+production.bundles/entry-claude+production.bundle.md](matrix/claude-production/source/entry-claude+production.bundles/entry-claude+production.bundle.md) | Actual compiled bundle |
| [matrix/claude-production/source/entry.md](matrix/claude-production/source/entry.md) | Public synthetic source |
| [matrix/claude-production/source/harness-claude.md](matrix/claude-production/source/harness-claude.md) | Public synthetic source |
| [matrix/claude-production/source/harness-codex.md](matrix/claude-production/source/harness-codex.md) | Public synthetic source |
| [matrix/claude-production/source/harness.md](matrix/claude-production/source/harness.md) | Public synthetic source |
| [matrix/claude-production/source/profiles/fixture.md](matrix/claude-production/source/profiles/fixture.md) | Public synthetic source |
| [matrix/claude-production/source/profiles/production.md](matrix/claude-production/source/profiles/production.md) | Public synthetic source |
| [matrix/claude-production/source/shape-only.md](matrix/claude-production/source/shape-only.md) | Public synthetic source |
| [matrix/claude-production.stderr](matrix/claude-production.stderr) | Observation method, protocol, index or deterministic evidence |
| [matrix/codex-fixture/entry-codex+fixture.bundles/child.bundle.md](matrix/codex-fixture/entry-codex+fixture.bundles/child.bundle.md) | Actual compiled bundle |
| [matrix/codex-fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](matrix/codex-fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual compiled bundle |
| [matrix/codex-fixture/source/child.md](matrix/codex-fixture/source/child.md) | Public synthetic source |
| [matrix/codex-fixture/source/entry-codex+fixture.bundles/child.bundle.md](matrix/codex-fixture/source/entry-codex+fixture.bundles/child.bundle.md) | Actual compiled bundle |
| [matrix/codex-fixture/source/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](matrix/codex-fixture/source/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual compiled bundle |
| [matrix/codex-fixture/source/entry.md](matrix/codex-fixture/source/entry.md) | Public synthetic source |
| [matrix/codex-fixture/source/harness-claude.md](matrix/codex-fixture/source/harness-claude.md) | Public synthetic source |
| [matrix/codex-fixture/source/harness-codex.md](matrix/codex-fixture/source/harness-codex.md) | Public synthetic source |
| [matrix/codex-fixture/source/harness.md](matrix/codex-fixture/source/harness.md) | Public synthetic source |
| [matrix/codex-fixture/source/profiles/fixture.md](matrix/codex-fixture/source/profiles/fixture.md) | Public synthetic source |
| [matrix/codex-fixture/source/profiles/production.md](matrix/codex-fixture/source/profiles/production.md) | Public synthetic source |
| [matrix/codex-fixture/source/shape-only.md](matrix/codex-fixture/source/shape-only.md) | Public synthetic source |
| [matrix/codex-fixture.stderr](matrix/codex-fixture.stderr) | Observation method, protocol, index or deterministic evidence |
| [matrix/codex-production/source/child.md](matrix/codex-production/source/child.md) | Public synthetic source |
| [matrix/codex-production/source/entry-codex+production.bundles/child.bundle.md](matrix/codex-production/source/entry-codex+production.bundles/child.bundle.md) | Actual compiled bundle |
| [matrix/codex-production/source/entry-codex+production.bundles/entry-codex+production.bundle.md](matrix/codex-production/source/entry-codex+production.bundles/entry-codex+production.bundle.md) | Actual compiled bundle |
| [matrix/codex-production/source/entry.md](matrix/codex-production/source/entry.md) | Public synthetic source |
| [matrix/codex-production/source/harness-claude.md](matrix/codex-production/source/harness-claude.md) | Public synthetic source |
| [matrix/codex-production/source/harness-codex.md](matrix/codex-production/source/harness-codex.md) | Public synthetic source |
| [matrix/codex-production/source/harness.md](matrix/codex-production/source/harness.md) | Public synthetic source |
| [matrix/codex-production/source/profiles/fixture.md](matrix/codex-production/source/profiles/fixture.md) | Public synthetic source |
| [matrix/codex-production/source/profiles/production.md](matrix/codex-production/source/profiles/production.md) | Public synthetic source |
| [matrix/codex-production/source/shape-only.md](matrix/codex-production/source/shape-only.md) | Public synthetic source |
| [matrix/codex-production.stderr](matrix/codex-production.stderr) | Observation method, protocol, index or deterministic evidence |
| [matrix.json](matrix.json) | Observation method, protocol, index or deterministic evidence |
| [observe.py](observe.py) | Observation method, protocol, index or deterministic evidence |
| [preflight.json](preflight.json) | Observation method, protocol, index or deterministic evidence |
| [preparation-failures.md](preparation-failures.md) | Every failed preparation observation |
| [prepare.py](prepare.py) | Observation method, protocol, index or deterministic evidence |
| [production-projection.json](production-projection.json) | Verified native projection or retained result |
| [publication-check.json](publication-check.json) | Verified publication boundary |
| [publication-check.py](publication-check.py) | Protected raw/hash and public deidentification checks |
| [result.json](result.json) | Verified native projection or retained result |
| [score.py](score.py) | Observation method, protocol, index or deterministic evidence |
| [source/child.md](source/child.md) | Public synthetic source |
| [source/entry.md](source/entry.md) | Public synthetic source |
| [source/harness-claude.md](source/harness-claude.md) | Public synthetic source |
| [source/harness-codex.md](source/harness-codex.md) | Public synthetic source |
| [source/harness.md](source/harness.md) | Public synthetic source |
| [source/profiles/fixture.md](source/profiles/fixture.md) | Public synthetic source |
| [source/profiles/production.md](source/profiles/production.md) | Public synthetic source |
| [source/shape-only.md](source/shape-only.md) | Public synthetic source |
| [summary.json](summary.json) | Aggregate verdict, context/turn bounds and cumulative usage |
| [todos.md](todos.md) | Completed delivery steps |
| [w05.md](w05.md) | Declared work |

## Links

| Resource | Link |
| --- | --- |
| Epic | [I20 E02](https://github.com/m2ux/prosiform/issues/894) |
| Epic draft | [PR901](https://github.com/m2ux/prosiform/pull/901) |
