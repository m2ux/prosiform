# E02 Review Repairs — November 2026

> Integration repair · Created 2026-11-30

## Executive Summary

The user authorizes the two findings from E02's further review to be corrected on the existing epic PR. Both corrections are committed at 770bea2b35360f69200f1a40e3eb6e433c63b93f and verified against their original failing inputs.

This record retains the repair scope, red/green regression evidence, complete checks, exact source identity and the byte bridge to previously accepted native consumers. The original failed review and native setup observations remain available unchanged.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [verification.json](verification.json) | Confirmed exact-head ready review, In Review board status and passing gates |
| [eval-harness.log](eval-harness.log) | Source-bound repair method, actual source/bundle or verification evidence |
| [existing-ci.json](existing-ci.json) | Source-bound repair method, actual source/bundle or verification evidence |
| [fixture-preparation-failure.log](fixture-preparation-failure.log) | Source-bound repair method, actual source/bundle or verification evidence |
| [focused-after.log](focused-after.log) | Source-bound repair method, actual source/bundle or verification evidence |
| [focused-before.log](focused-before.log) | Source-bound repair method, actual source/bundle or verification evidence |
| [format-preparation-failure.log](format-preparation-failure.log) | Source-bound repair method, actual source/bundle or verification evidence |
| [graph/contexts.json](graph/contexts.json) | Source-bound repair method, actual source/bundle or verification evidence |
| [graph/discarded-incremental-index.log](graph/discarded-incremental-index.log) | Source-bound repair method, actual source/bundle or verification evidence |
| [graph/imports.json](graph/imports.json) | Source-bound repair method, actual source/bundle or verification evidence |
| [graph/index.log](graph/index.log) | Source-bound repair method, actual source/bundle or verification evidence |
| [graph/paths.json](graph/paths.json) | Source-bound repair method, actual source/bundle or verification evidence |
| [graph/status-after.txt](graph/status-after.txt) | Source-bound repair method, actual source/bundle or verification evidence |
| [graph/status-before.txt](graph/status-before.txt) | Source-bound repair method, actual source/bundle or verification evidence |
| [graph/surface.json](graph/surface.json) | Source-bound repair method, actual source/bundle or verification evidence |
| [graph/traces.json](graph/traces.json) | Source-bound repair method, actual source/bundle or verification evidence |
| [graph/unavailable-relevance-path.json](graph/unavailable-relevance-path.json) | Source-bound repair method, actual source/bundle or verification evidence |
| [graph-method.md](graph-method.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [links.log](links.log) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-fixture/entry-claude+fixture.bundles/child.bundle.md](native-bridge/claude-fixture/entry-claude+fixture.bundles/child.bundle.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-fixture/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md](native-bridge/claude-fixture/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-fixture/source/child.md](native-bridge/claude-fixture/source/child.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-fixture/source/entry.md](native-bridge/claude-fixture/source/entry.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-fixture/source/harness-claude.md](native-bridge/claude-fixture/source/harness-claude.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-fixture/source/harness-codex.md](native-bridge/claude-fixture/source/harness-codex.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-fixture/source/harness.md](native-bridge/claude-fixture/source/harness.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-fixture/source/profiles/fixture.md](native-bridge/claude-fixture/source/profiles/fixture.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-fixture/source/profiles/production.md](native-bridge/claude-fixture/source/profiles/production.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-fixture/source/shape-only.md](native-bridge/claude-fixture/source/shape-only.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-production/entry-claude+production.bundles/child.bundle.md](native-bridge/claude-production/entry-claude+production.bundles/child.bundle.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-production/entry-claude+production.bundles/entry-claude+production.bundle.md](native-bridge/claude-production/entry-claude+production.bundles/entry-claude+production.bundle.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-production/source/child.md](native-bridge/claude-production/source/child.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-production/source/entry.md](native-bridge/claude-production/source/entry.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-production/source/harness-claude.md](native-bridge/claude-production/source/harness-claude.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-production/source/harness-codex.md](native-bridge/claude-production/source/harness-codex.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-production/source/harness.md](native-bridge/claude-production/source/harness.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-production/source/profiles/fixture.md](native-bridge/claude-production/source/profiles/fixture.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-production/source/profiles/production.md](native-bridge/claude-production/source/profiles/production.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/claude-production/source/shape-only.md](native-bridge/claude-production/source/shape-only.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-fixture/entry-codex+fixture.bundles/child.bundle.md](native-bridge/codex-fixture/entry-codex+fixture.bundles/child.bundle.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](native-bridge/codex-fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-fixture/source/child.md](native-bridge/codex-fixture/source/child.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-fixture/source/entry.md](native-bridge/codex-fixture/source/entry.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-fixture/source/harness-claude.md](native-bridge/codex-fixture/source/harness-claude.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-fixture/source/harness-codex.md](native-bridge/codex-fixture/source/harness-codex.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-fixture/source/harness.md](native-bridge/codex-fixture/source/harness.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-fixture/source/profiles/fixture.md](native-bridge/codex-fixture/source/profiles/fixture.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-fixture/source/profiles/production.md](native-bridge/codex-fixture/source/profiles/production.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-fixture/source/shape-only.md](native-bridge/codex-fixture/source/shape-only.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-production/entry-codex+production.bundles/child.bundle.md](native-bridge/codex-production/entry-codex+production.bundles/child.bundle.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-production/entry-codex+production.bundles/entry-codex+production.bundle.md](native-bridge/codex-production/entry-codex+production.bundles/entry-codex+production.bundle.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-production/source/child.md](native-bridge/codex-production/source/child.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-production/source/entry.md](native-bridge/codex-production/source/entry.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-production/source/harness-claude.md](native-bridge/codex-production/source/harness-claude.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-production/source/harness-codex.md](native-bridge/codex-production/source/harness-codex.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-production/source/harness.md](native-bridge/codex-production/source/harness.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-production/source/profiles/fixture.md](native-bridge/codex-production/source/profiles/fixture.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-production/source/profiles/production.md](native-bridge/codex-production/source/profiles/production.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge/codex-production/source/shape-only.md](native-bridge/codex-production/source/shape-only.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [native-bridge.json](native-bridge.json) | Source-bound repair method, actual source/bundle or verification evidence |
| [plan.md](plan.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [reproductions.json](reproductions.json) | Source-bound repair method, actual source/bundle or verification evidence |
| [required-checks.log](required-checks.log) | Source-bound repair method, actual source/bundle or verification evidence |
| [result.md](result.md) | Source-bound repair method, actual source/bundle or verification evidence |
| [source-identity.json](source-identity.json) | Source-bound repair method, actual source/bundle or verification evidence |
| [todos.md](todos.md) | Source-bound repair method, actual source/bundle or verification evidence |

## Links

| Resource | Link |
| --- | --- |
| Epic | https://github.com/m2ux/prosiform/issues/894 |
| Existing review | https://github.com/m2ux/prosiform/pull/901 |
