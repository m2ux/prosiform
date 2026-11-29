# Bounded Profile Consumption Evidence

> I20 E02 W05 · Created 2026-11-29

Observe the selected public synthetic setting in an actual compiled child. The [protocol](../2026-11-26-prosiform-preset-architecture/scoped-substitution/observation-protocol.md) binds source, native context cap and scoring before inference; the [report](../2026-11-26-prosiform-preset-architecture/scoped-substitution/observation-report.md) records final evidence and limits.

The [guide specimens](../2026-11-29-894-i20-e02-w04-scope-guide-and-preset/results.md) establish the public source pattern. The four-way deterministic [matrix](matrix.json) covers harness/profile composition. Two native contexts consume only the selected Codex child, fixture then production. Raw captures stay local outside repository history.

## Principal Inputs

- [Authored entry](source/entry.md), [consuming child](source/child.md), [unchanged prompt](consumer-prompt.txt), [exact pins](freeze.json).
- Fixture: [root](matrix/codex-fixture/source/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md), [child](matrix/codex-fixture/source/entry-codex+fixture.bundles/child.bundle.md), [profile field](matrix/codex-fixture/source/profiles/fixture.md#board-number).
- Production: [root](matrix/codex-production/source/entry-codex+production.bundles/entry-codex+production.bundle.md), [child](matrix/codex-production/source/entry-codex+production.bundles/child.bundle.md), [profile field](matrix/codex-production/source/profiles/production.md#board-number).

## Artifacts

| Artifact | What It Holds |
| --- | --- |
| [analysis.md](analysis.md) | Source and publication boundary |
| [calibrate.py](calibrate.py) | Offline positive and negative scorer controls |
| [calibration.json](calibration.json) | Positive and negative calibration outcomes; zero native contexts |
| [change-list.md](change-list.md) | Applied and held scope changes |
| [consumer-prompt.txt](consumer-prompt.txt) | Byte-identical instruction for both native contexts |
| [failure-audit.py](failure-audit.py) | Deterministic diagnostic output |
| [fixture-projection.json](fixture-projection.json) | Verified public-safe fixture native receipts |
| [follow-up-readonly/calibrate.py](follow-up-readonly/calibrate.py) | Deterministic diagnostic output |
| [follow-up-readonly/calibration.json](follow-up-readonly/calibration.json) | Deterministic diagnostic output |
| [follow-up-readonly/claude-fixture.stderr](follow-up-readonly/claude-fixture.stderr) | Deterministic diagnostic output |
| [follow-up-readonly/claude-production.stderr](follow-up-readonly/claude-production.stderr) | Deterministic diagnostic output |
| [follow-up-readonly/codex-fixture.stderr](follow-up-readonly/codex-fixture.stderr) | Deterministic diagnostic output |
| [follow-up-readonly/codex-production.stderr](follow-up-readonly/codex-production.stderr) | Deterministic diagnostic output |
| [follow-up-readonly/entry-claude+fixture.bundles/child.bundle.md](follow-up-readonly/entry-claude+fixture.bundles/child.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md](follow-up-readonly/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-claude+production.bundles/child.bundle.md](follow-up-readonly/entry-claude+production.bundles/child.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-claude+production.bundles/entry-claude+production.bundle.md](follow-up-readonly/entry-claude+production.bundles/entry-claude+production.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-codex+fixture.bundles/child.bundle.md](follow-up-readonly/entry-codex+fixture.bundles/child.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](follow-up-readonly/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-codex+production.bundles/child.bundle.md](follow-up-readonly/entry-codex+production.bundles/child.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/entry-codex+production.bundles/entry-codex+production.bundle.md](follow-up-readonly/entry-codex+production.bundles/entry-codex+production.bundle.md) | Actual compiled bundle |
| [follow-up-readonly/freeze.json](follow-up-readonly/freeze.json) | Deterministic diagnostic output |
| [follow-up-readonly/layout-proof.json](follow-up-readonly/layout-proof.json) | Deterministic diagnostic output |
| [follow-up-readonly/matrix.json](follow-up-readonly/matrix.json) | Deterministic diagnostic output |
| [follow-up-readonly/observe.py](follow-up-readonly/observe.py) | Deterministic diagnostic output |
| [follow-up-readonly/preflight.json](follow-up-readonly/preflight.json) | Deterministic diagnostic output |
| [follow-up-readonly/prepare.py](follow-up-readonly/prepare.py) | Deterministic diagnostic output |
| [follow-up-readonly/protocol.md](follow-up-readonly/protocol.md) | Deterministic diagnostic output |
| [follow-up-readonly/score.py](follow-up-readonly/score.py) | Deterministic diagnostic output |
| [follow-up-readonly/source/child.md](follow-up-readonly/source/child.md) | Public synthetic source |
| [follow-up-readonly/source/entry.md](follow-up-readonly/source/entry.md) | Public synthetic source |
| [follow-up-readonly/source/harness-claude.md](follow-up-readonly/source/harness-claude.md) | Public synthetic source |
| [follow-up-readonly/source/harness-codex.md](follow-up-readonly/source/harness-codex.md) | Public synthetic source |
| [follow-up-readonly/source/harness.md](follow-up-readonly/source/harness.md) | Public synthetic source |
| [follow-up-readonly/source/profiles/fixture.md](follow-up-readonly/source/profiles/fixture.md) | Public synthetic source |
| [follow-up-readonly/source/profiles/production.md](follow-up-readonly/source/profiles/production.md) | Public synthetic source |
| [follow-up-readonly/source/shape-only.md](follow-up-readonly/source/shape-only.md) | Public synthetic source |
| [freeze.json](freeze.json) | Exact source, client, compiler, method, input and output hashes |
| [frozen-fixture-projection.json](frozen-fixture-projection.json) | Deterministic diagnostic output |
| [frozen-production-projection.json](frozen-production-projection.json) | Deterministic diagnostic output |
| [frozen-scorer-result.json](frozen-scorer-result.json) | Deterministic diagnostic output |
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
| [matrix/claude-fixture.stderr](matrix/claude-fixture.stderr) | Deterministic diagnostic output |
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
| [matrix/claude-production.stderr](matrix/claude-production.stderr) | Deterministic diagnostic output |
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
| [matrix/codex-fixture.stderr](matrix/codex-fixture.stderr) | Deterministic diagnostic output |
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
| [matrix/codex-production.stderr](matrix/codex-production.stderr) | Deterministic diagnostic output |
| [matrix.json](matrix.json) | Four actual deterministic compile observations |
| [observe.py](observe.py) | Existing native bridge with protected actual-receipt capture |
| [preflight.json](preflight.json) | Configuration-only readback; zero native contexts |
| [preparation-failures.md](preparation-failures.md) | Every failed preparation observation |
| [prepare.py](prepare.py) | Source-bound compile and freeze method |
| [production-projection.json](production-projection.json) | Verified public-safe production native receipts |
| [publication-check.json](publication-check.json) | Projection, input and index verification |
| [publication-check.py](publication-check.py) | Deterministic diagnostic output |
| [result.json](result.json) | Actual verdicts, context count and cumulative usage |
| [score.py](score.py) | Independent consumption and public-projection scorer |
| [source/child.md](source/child.md) | Public synthetic source |
| [source/entry.md](source/entry.md) | Public synthetic source |
| [source/harness-claude.md](source/harness-claude.md) | Public synthetic source |
| [source/harness-codex.md](source/harness-codex.md) | Public synthetic source |
| [source/harness.md](source/harness.md) | Public synthetic source |
| [source/profiles/fixture.md](source/profiles/fixture.md) | Public synthetic source |
| [source/profiles/production.md](source/profiles/production.md) | Public synthetic source |
| [source/shape-only.md](source/shape-only.md) | Public synthetic source |
| [todos.md](todos.md) | Delivery steps |
| [w05.md](w05.md) | Declared work and test boundary |

## Links

| Resource | Link |
| --- | --- |
| Epic | [I20 E02](https://github.com/m2ux/prosiform/issues/894) |
| Epic draft | [PR 901](https://github.com/m2ux/prosiform/pull/901) |
