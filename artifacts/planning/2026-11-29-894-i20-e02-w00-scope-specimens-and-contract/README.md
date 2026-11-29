# Scope Specimens And Contract

> I20 E02 W00 · Created 2026-11-29

Public synthetic sources and actual compiler outputs support the [scope scrutiny recommendation](../2026-11-26-prosiform-preset-architecture/scoped-substitution/scrutiny.md). Start with the [source/bundle observations](observations.md), [failures and candidate limits](failures.md), and [delivery analysis](analysis.md).

The accepted source is dd5a4817683f3f639d5dd4d9943218b1a4ed0b6f. This record establishes syntax/boundary scrutiny and bounded transport feasibility; production implementation and native acceptance remain separate.

## Artifacts

| Artifact | What It Holds |
| --- | --- |
| [analysis.md](analysis.md) | Admission result, scope and fit |
| [compiler-identity.json](compiler-identity.json) | Accepted compiler paths/hashes and installed release identity |
| [contract-expectations.json](contract-expectations.json) | Authored entry/layer requirements |
| [executed-method-d0224cbc37454a20dca593a401d0a013b41131dbaf125d3ad2e4496969eedca0.py](executed-method-d0224cbc37454a20dca593a401d0a013b41131dbaf125d3ad2e4496969eedca0.py) | Retained evidence method |
| [executed-proof-3c398c6b7462542bb0d12dd497acfef1d702bda9db6e9179cdd59fe16b98bc3a.py](executed-proof-3c398c6b7462542bb0d12dd497acfef1d702bda9db6e9179cdd59fe16b98bc3a.py) | Retained evidence method |
| [failed-method-v1.py](failed-method-v1.py) | Retained first relevance method |
| [failures.md](failures.md) | Failed observations, method corrections and unsupported boundaries |
| [historical-hashes.json](historical-hashes.json) | Historical specimens before maintained documentation edits |
| [methods.py](methods.py) | Reproducible source/bundle method and bounded adapter |
| [observations/cached-explicit-stub/process.stderr](observations/cached-explicit-stub/process.stderr) | Captured process diagnostic stream |
| [observations/cached-explicit-stub/result.json](observations/cached-explicit-stub/result.json) | Evidence checks, hashes or expectations |
| [observations/cached-explicit-stub/source/child.md](observations/cached-explicit-stub/source/child.md) | Public synthetic source |
| [observations/cached-explicit-stub/source/entry.md](observations/cached-explicit-stub/source/entry.md) | Public synthetic source |
| [observations/cached-explicit-stub/source/profiles/current.md](observations/cached-explicit-stub/source/profiles/current.md) | Public synthetic source |
| [observations/cached-explicit-stub/source/profiles/fixture.md](observations/cached-explicit-stub/source/profiles/fixture.md) | Public synthetic source |
| [observations/cached-explicit-stub/source/profiles/production.md](observations/cached-explicit-stub/source/profiles/production.md) | Public synthetic source |
| [observations/cached-explicit-stub/stderr](observations/cached-explicit-stub/stderr) | Actual compiler diagnostic stream |
| [observations/cached-explicit-stub/stdout](observations/cached-explicit-stub/stdout) | Actual compiler standard output |
| [observations/candidate-cached-run-activation/process.stderr](observations/candidate-cached-run-activation/process.stderr) | Captured process diagnostic stream |
| [observations/candidate-cached-run-activation/result.json](observations/candidate-cached-run-activation/result.json) | Evidence checks, hashes or expectations |
| [observations/candidate-cached-run-activation/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](observations/candidate-cached-run-activation/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual emitted bundle |
| [observations/candidate-cached-run-activation/source/child.md](observations/candidate-cached-run-activation/source/child.md) | Public synthetic source |
| [observations/candidate-cached-run-activation/source/entry.md](observations/candidate-cached-run-activation/source/entry.md) | Public synthetic source |
| [observations/candidate-cached-run-activation/source/harness-claude.md](observations/candidate-cached-run-activation/source/harness-claude.md) | Public synthetic source |
| [observations/candidate-cached-run-activation/source/harness-codex.md](observations/candidate-cached-run-activation/source/harness-codex.md) | Public synthetic source |
| [observations/candidate-cached-run-activation/source/harness.md](observations/candidate-cached-run-activation/source/harness.md) | Public synthetic source |
| [observations/candidate-cached-run-activation/source/profiles/fixture.md](observations/candidate-cached-run-activation/source/profiles/fixture.md) | Public synthetic source |
| [observations/candidate-cached-run-activation/source/profiles/production.md](observations/candidate-cached-run-activation/source/profiles/production.md) | Public synthetic source |
| [observations/candidate-cached-run-activation/source/shape-only.md](observations/candidate-cached-run-activation/source/shape-only.md) | Public synthetic source |
| [observations/candidate-cached-run-activation/stderr](observations/candidate-cached-run-activation/stderr) | Actual compiler diagnostic stream |
| [observations/candidate-cached-run-activation/stdout](observations/candidate-cached-run-activation/stdout) | Actual compiler standard output |
| [observations/candidate-claude-fixture/process.stderr](observations/candidate-claude-fixture/process.stderr) | Captured process diagnostic stream |
| [observations/candidate-claude-fixture/result.json](observations/candidate-claude-fixture/result.json) | Evidence checks, hashes or expectations |
| [observations/candidate-claude-fixture/source/bundles/fixture/entry-claude+fixture.bundles/child.bundle.md](observations/candidate-claude-fixture/source/bundles/fixture/entry-claude+fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/candidate-claude-fixture/source/bundles/fixture/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md](observations/candidate-claude-fixture/source/bundles/fixture/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md) | Actual emitted bundle |
| [observations/candidate-claude-fixture/source/child.md](observations/candidate-claude-fixture/source/child.md) | Public synthetic source |
| [observations/candidate-claude-fixture/source/entry.md](observations/candidate-claude-fixture/source/entry.md) | Public synthetic source |
| [observations/candidate-claude-fixture/source/harness-claude.md](observations/candidate-claude-fixture/source/harness-claude.md) | Public synthetic source |
| [observations/candidate-claude-fixture/source/harness-codex.md](observations/candidate-claude-fixture/source/harness-codex.md) | Public synthetic source |
| [observations/candidate-claude-fixture/source/harness.md](observations/candidate-claude-fixture/source/harness.md) | Public synthetic source |
| [observations/candidate-claude-fixture/source/profiles/fixture.md](observations/candidate-claude-fixture/source/profiles/fixture.md) | Public synthetic source |
| [observations/candidate-claude-fixture/source/profiles/production.md](observations/candidate-claude-fixture/source/profiles/production.md) | Public synthetic source |
| [observations/candidate-claude-fixture/source/shape-only.md](observations/candidate-claude-fixture/source/shape-only.md) | Public synthetic source |
| [observations/candidate-claude-fixture/stderr](observations/candidate-claude-fixture/stderr) | Actual compiler diagnostic stream |
| [observations/candidate-claude-fixture/stdout](observations/candidate-claude-fixture/stdout) | Actual compiler standard output |
| [observations/candidate-claude-production/process.stderr](observations/candidate-claude-production/process.stderr) | Captured process diagnostic stream |
| [observations/candidate-claude-production/result.json](observations/candidate-claude-production/result.json) | Evidence checks, hashes or expectations |
| [observations/candidate-claude-production/source/bundles/production/entry-claude+production.bundles/child.bundle.md](observations/candidate-claude-production/source/bundles/production/entry-claude+production.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/candidate-claude-production/source/bundles/production/entry-claude+production.bundles/entry-claude+production.bundle.md](observations/candidate-claude-production/source/bundles/production/entry-claude+production.bundles/entry-claude+production.bundle.md) | Actual emitted bundle |
| [observations/candidate-claude-production/source/child.md](observations/candidate-claude-production/source/child.md) | Public synthetic source |
| [observations/candidate-claude-production/source/entry.md](observations/candidate-claude-production/source/entry.md) | Public synthetic source |
| [observations/candidate-claude-production/source/harness-claude.md](observations/candidate-claude-production/source/harness-claude.md) | Public synthetic source |
| [observations/candidate-claude-production/source/harness-codex.md](observations/candidate-claude-production/source/harness-codex.md) | Public synthetic source |
| [observations/candidate-claude-production/source/harness.md](observations/candidate-claude-production/source/harness.md) | Public synthetic source |
| [observations/candidate-claude-production/source/profiles/fixture.md](observations/candidate-claude-production/source/profiles/fixture.md) | Public synthetic source |
| [observations/candidate-claude-production/source/profiles/production.md](observations/candidate-claude-production/source/profiles/production.md) | Public synthetic source |
| [observations/candidate-claude-production/source/shape-only.md](observations/candidate-claude-production/source/shape-only.md) | Public synthetic source |
| [observations/candidate-claude-production/stderr](observations/candidate-claude-production/stderr) | Actual compiler diagnostic stream |
| [observations/candidate-claude-production/stdout](observations/candidate-claude-production/stdout) | Actual compiler standard output |
| [observations/candidate-codex-fixture/process.stderr](observations/candidate-codex-fixture/process.stderr) | Captured process diagnostic stream |
| [observations/candidate-codex-fixture/result.json](observations/candidate-codex-fixture/result.json) | Evidence checks, hashes or expectations |
| [observations/candidate-codex-fixture/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md](observations/candidate-codex-fixture/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/candidate-codex-fixture/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](observations/candidate-codex-fixture/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual emitted bundle |
| [observations/candidate-codex-fixture/source/child.md](observations/candidate-codex-fixture/source/child.md) | Public synthetic source |
| [observations/candidate-codex-fixture/source/entry.md](observations/candidate-codex-fixture/source/entry.md) | Public synthetic source |
| [observations/candidate-codex-fixture/source/harness-claude.md](observations/candidate-codex-fixture/source/harness-claude.md) | Public synthetic source |
| [observations/candidate-codex-fixture/source/harness-codex.md](observations/candidate-codex-fixture/source/harness-codex.md) | Public synthetic source |
| [observations/candidate-codex-fixture/source/harness.md](observations/candidate-codex-fixture/source/harness.md) | Public synthetic source |
| [observations/candidate-codex-fixture/source/profiles/fixture.md](observations/candidate-codex-fixture/source/profiles/fixture.md) | Public synthetic source |
| [observations/candidate-codex-fixture/source/profiles/production.md](observations/candidate-codex-fixture/source/profiles/production.md) | Public synthetic source |
| [observations/candidate-codex-fixture/source/shape-only.md](observations/candidate-codex-fixture/source/shape-only.md) | Public synthetic source |
| [observations/candidate-codex-fixture/stderr](observations/candidate-codex-fixture/stderr) | Actual compiler diagnostic stream |
| [observations/candidate-codex-fixture/stdout](observations/candidate-codex-fixture/stdout) | Actual compiler standard output |
| [observations/candidate-codex-production/process.stderr](observations/candidate-codex-production/process.stderr) | Captured process diagnostic stream |
| [observations/candidate-codex-production/result.json](observations/candidate-codex-production/result.json) | Evidence checks, hashes or expectations |
| [observations/candidate-codex-production/source/bundles/production/entry-codex+production.bundles/child.bundle.md](observations/candidate-codex-production/source/bundles/production/entry-codex+production.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/candidate-codex-production/source/bundles/production/entry-codex+production.bundles/entry-codex+production.bundle.md](observations/candidate-codex-production/source/bundles/production/entry-codex+production.bundles/entry-codex+production.bundle.md) | Actual emitted bundle |
| [observations/candidate-codex-production/source/child.md](observations/candidate-codex-production/source/child.md) | Public synthetic source |
| [observations/candidate-codex-production/source/entry.md](observations/candidate-codex-production/source/entry.md) | Public synthetic source |
| [observations/candidate-codex-production/source/harness-claude.md](observations/candidate-codex-production/source/harness-claude.md) | Public synthetic source |
| [observations/candidate-codex-production/source/harness-codex.md](observations/candidate-codex-production/source/harness-codex.md) | Public synthetic source |
| [observations/candidate-codex-production/source/harness.md](observations/candidate-codex-production/source/harness.md) | Public synthetic source |
| [observations/candidate-codex-production/source/profiles/fixture.md](observations/candidate-codex-production/source/profiles/fixture.md) | Public synthetic source |
| [observations/candidate-codex-production/source/profiles/production.md](observations/candidate-codex-production/source/profiles/production.md) | Public synthetic source |
| [observations/candidate-codex-production/source/shape-only.md](observations/candidate-codex-production/source/shape-only.md) | Public synthetic source |
| [observations/candidate-codex-production/stderr](observations/candidate-codex-production/stderr) | Actual compiler diagnostic stream |
| [observations/candidate-codex-production/stdout](observations/candidate-codex-production/stdout) | Actual compiler standard output |
| [observations/candidate-conflicting-profile/process.stderr](observations/candidate-conflicting-profile/process.stderr) | Captured process diagnostic stream |
| [observations/candidate-conflicting-profile/result.json](observations/candidate-conflicting-profile/result.json) | Evidence checks, hashes or expectations |
| [observations/candidate-conflicting-profile/source/child.md](observations/candidate-conflicting-profile/source/child.md) | Public synthetic source |
| [observations/candidate-conflicting-profile/source/entry.md](observations/candidate-conflicting-profile/source/entry.md) | Public synthetic source |
| [observations/candidate-conflicting-profile/source/harness-claude.md](observations/candidate-conflicting-profile/source/harness-claude.md) | Public synthetic source |
| [observations/candidate-conflicting-profile/source/harness-codex.md](observations/candidate-conflicting-profile/source/harness-codex.md) | Public synthetic source |
| [observations/candidate-conflicting-profile/source/harness.md](observations/candidate-conflicting-profile/source/harness.md) | Public synthetic source |
| [observations/candidate-conflicting-profile/source/profiles/fixture.md](observations/candidate-conflicting-profile/source/profiles/fixture.md) | Public synthetic source |
| [observations/candidate-conflicting-profile/source/profiles/production.md](observations/candidate-conflicting-profile/source/profiles/production.md) | Public synthetic source |
| [observations/candidate-conflicting-profile/source/shape-only.md](observations/candidate-conflicting-profile/source/shape-only.md) | Public synthetic source |
| [observations/candidate-conflicting-profile/stderr](observations/candidate-conflicting-profile/stderr) | Actual compiler diagnostic stream |
| [observations/candidate-conflicting-profile/stdout](observations/candidate-conflicting-profile/stdout) | Actual compiler standard output |
| [observations/candidate-missing-profile/process.stderr](observations/candidate-missing-profile/process.stderr) | Captured process diagnostic stream |
| [observations/candidate-missing-profile/result.json](observations/candidate-missing-profile/result.json) | Evidence checks, hashes or expectations |
| [observations/candidate-missing-profile/source/bundles/fixture/entry-codex.bundles/child.bundle.md](observations/candidate-missing-profile/source/bundles/fixture/entry-codex.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/candidate-missing-profile/source/bundles/fixture/entry-codex.bundles/entry-codex.bundle.md](observations/candidate-missing-profile/source/bundles/fixture/entry-codex.bundles/entry-codex.bundle.md) | Actual emitted bundle |
| [observations/candidate-missing-profile/source/child.md](observations/candidate-missing-profile/source/child.md) | Public synthetic source |
| [observations/candidate-missing-profile/source/entry.md](observations/candidate-missing-profile/source/entry.md) | Public synthetic source |
| [observations/candidate-missing-profile/source/harness-claude.md](observations/candidate-missing-profile/source/harness-claude.md) | Public synthetic source |
| [observations/candidate-missing-profile/source/harness-codex.md](observations/candidate-missing-profile/source/harness-codex.md) | Public synthetic source |
| [observations/candidate-missing-profile/source/harness.md](observations/candidate-missing-profile/source/harness.md) | Public synthetic source |
| [observations/candidate-missing-profile/source/profiles/current.md](observations/candidate-missing-profile/source/profiles/current.md) | Public synthetic source |
| [observations/candidate-missing-profile/source/profiles/fixture.md](observations/candidate-missing-profile/source/profiles/fixture.md) | Public synthetic source |
| [observations/candidate-missing-profile/source/profiles/production.md](observations/candidate-missing-profile/source/profiles/production.md) | Public synthetic source |
| [observations/candidate-missing-profile/source/shape-only.md](observations/candidate-missing-profile/source/shape-only.md) | Public synthetic source |
| [observations/candidate-missing-profile/stderr](observations/candidate-missing-profile/stderr) | Actual compiler diagnostic stream |
| [observations/candidate-missing-profile/stdout](observations/candidate-missing-profile/stdout) | Actual compiler standard output |
| [observations/candidate-missing-profile-v2/process.stderr](observations/candidate-missing-profile-v2/process.stderr) | Captured process diagnostic stream |
| [observations/candidate-missing-profile-v2/result.json](observations/candidate-missing-profile-v2/result.json) | Evidence checks, hashes or expectations |
| [observations/candidate-missing-profile-v2/source/child.md](observations/candidate-missing-profile-v2/source/child.md) | Public synthetic source |
| [observations/candidate-missing-profile-v2/source/entry.md](observations/candidate-missing-profile-v2/source/entry.md) | Public synthetic source |
| [observations/candidate-missing-profile-v2/source/harness-claude.md](observations/candidate-missing-profile-v2/source/harness-claude.md) | Public synthetic source |
| [observations/candidate-missing-profile-v2/source/harness-codex.md](observations/candidate-missing-profile-v2/source/harness-codex.md) | Public synthetic source |
| [observations/candidate-missing-profile-v2/source/harness.md](observations/candidate-missing-profile-v2/source/harness.md) | Public synthetic source |
| [observations/candidate-missing-profile-v2/source/profiles/current.md](observations/candidate-missing-profile-v2/source/profiles/current.md) | Public synthetic source |
| [observations/candidate-missing-profile-v2/source/profiles/fixture.md](observations/candidate-missing-profile-v2/source/profiles/fixture.md) | Public synthetic source |
| [observations/candidate-missing-profile-v2/source/profiles/production.md](observations/candidate-missing-profile-v2/source/profiles/production.md) | Public synthetic source |
| [observations/candidate-missing-profile-v2/source/shape-only.md](observations/candidate-missing-profile-v2/source/shape-only.md) | Public synthetic source |
| [observations/candidate-missing-profile-v2/stderr](observations/candidate-missing-profile-v2/stderr) | Actual compiler diagnostic stream |
| [observations/candidate-missing-profile-v2/stdout](observations/candidate-missing-profile-v2/stdout) | Actual compiler standard output |
| [observations/candidate-nested-run-inactive/process.stderr](observations/candidate-nested-run-inactive/process.stderr) | Captured process diagnostic stream |
| [observations/candidate-nested-run-inactive/result.json](observations/candidate-nested-run-inactive/result.json) | Evidence checks, hashes or expectations |
| [observations/candidate-nested-run-inactive/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](observations/candidate-nested-run-inactive/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual emitted bundle |
| [observations/candidate-nested-run-inactive/source/child.md](observations/candidate-nested-run-inactive/source/child.md) | Public synthetic source |
| [observations/candidate-nested-run-inactive/source/entry.md](observations/candidate-nested-run-inactive/source/entry.md) | Public synthetic source |
| [observations/candidate-nested-run-inactive/source/harness-claude.md](observations/candidate-nested-run-inactive/source/harness-claude.md) | Public synthetic source |
| [observations/candidate-nested-run-inactive/source/harness-codex.md](observations/candidate-nested-run-inactive/source/harness-codex.md) | Public synthetic source |
| [observations/candidate-nested-run-inactive/source/harness.md](observations/candidate-nested-run-inactive/source/harness.md) | Public synthetic source |
| [observations/candidate-nested-run-inactive/source/profiles/fixture.md](observations/candidate-nested-run-inactive/source/profiles/fixture.md) | Public synthetic source |
| [observations/candidate-nested-run-inactive/source/profiles/production.md](observations/candidate-nested-run-inactive/source/profiles/production.md) | Public synthetic source |
| [observations/candidate-nested-run-inactive/source/shape-only.md](observations/candidate-nested-run-inactive/source/shape-only.md) | Public synthetic source |
| [observations/candidate-nested-run-inactive/stderr](observations/candidate-nested-run-inactive/stderr) | Actual compiler diagnostic stream |
| [observations/candidate-nested-run-inactive/stdout](observations/candidate-nested-run-inactive/stdout) | Actual compiler standard output |
| [observations/candidate-transitive-reach/process.stderr](observations/candidate-transitive-reach/process.stderr) | Captured process diagnostic stream |
| [observations/candidate-transitive-reach/result.json](observations/candidate-transitive-reach/result.json) | Evidence checks, hashes or expectations |
| [observations/candidate-transitive-reach/source/child.md](observations/candidate-transitive-reach/source/child.md) | Public synthetic source |
| [observations/candidate-transitive-reach/source/entry.md](observations/candidate-transitive-reach/source/entry.md) | Public synthetic source |
| [observations/candidate-transitive-reach/source/grandchild.md](observations/candidate-transitive-reach/source/grandchild.md) | Public synthetic source |
| [observations/candidate-transitive-reach/source/harness-claude.md](observations/candidate-transitive-reach/source/harness-claude.md) | Public synthetic source |
| [observations/candidate-transitive-reach/source/harness-codex.md](observations/candidate-transitive-reach/source/harness-codex.md) | Public synthetic source |
| [observations/candidate-transitive-reach/source/harness.md](observations/candidate-transitive-reach/source/harness.md) | Public synthetic source |
| [observations/candidate-transitive-reach/source/profiles/fixture.md](observations/candidate-transitive-reach/source/profiles/fixture.md) | Public synthetic source |
| [observations/candidate-transitive-reach/source/profiles/production.md](observations/candidate-transitive-reach/source/profiles/production.md) | Public synthetic source |
| [observations/candidate-transitive-reach/source/shape-only.md](observations/candidate-transitive-reach/source/shape-only.md) | Public synthetic source |
| [observations/candidate-transitive-reach/stderr](observations/candidate-transitive-reach/stderr) | Actual compiler diagnostic stream |
| [observations/candidate-transitive-reach/stdout](observations/candidate-transitive-reach/stdout) | Actual compiler standard output |
| [observations/candidate-transitive-reach-v2/process.stderr](observations/candidate-transitive-reach-v2/process.stderr) | Captured process diagnostic stream |
| [observations/candidate-transitive-reach-v2/result.json](observations/candidate-transitive-reach-v2/result.json) | Evidence checks, hashes or expectations |
| [observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md](observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual emitted bundle |
| [observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/grandchild.bundle.md](observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/grandchild.bundle.md) | Actual emitted bundle |
| [observations/candidate-transitive-reach-v2/source/child.md](observations/candidate-transitive-reach-v2/source/child.md) | Public synthetic source |
| [observations/candidate-transitive-reach-v2/source/entry.md](observations/candidate-transitive-reach-v2/source/entry.md) | Public synthetic source |
| [observations/candidate-transitive-reach-v2/source/grandchild.md](observations/candidate-transitive-reach-v2/source/grandchild.md) | Public synthetic source |
| [observations/candidate-transitive-reach-v2/source/harness-claude.md](observations/candidate-transitive-reach-v2/source/harness-claude.md) | Public synthetic source |
| [observations/candidate-transitive-reach-v2/source/harness-codex.md](observations/candidate-transitive-reach-v2/source/harness-codex.md) | Public synthetic source |
| [observations/candidate-transitive-reach-v2/source/harness.md](observations/candidate-transitive-reach-v2/source/harness.md) | Public synthetic source |
| [observations/candidate-transitive-reach-v2/source/profiles/fixture.md](observations/candidate-transitive-reach-v2/source/profiles/fixture.md) | Public synthetic source |
| [observations/candidate-transitive-reach-v2/source/profiles/production.md](observations/candidate-transitive-reach-v2/source/profiles/production.md) | Public synthetic source |
| [observations/candidate-transitive-reach-v2/source/shape-only.md](observations/candidate-transitive-reach-v2/source/shape-only.md) | Public synthetic source |
| [observations/candidate-transitive-reach-v2/stderr](observations/candidate-transitive-reach-v2/stderr) | Actual compiler diagnostic stream |
| [observations/candidate-transitive-reach-v2/stdout](observations/candidate-transitive-reach-v2/stdout) | Actual compiler standard output |
| [observations/document-writer-only/process.stderr](observations/document-writer-only/process.stderr) | Captured process diagnostic stream |
| [observations/document-writer-only/result.json](observations/document-writer-only/result.json) | Evidence checks, hashes or expectations |
| [observations/document-writer-only/source/bundles/fixture/entry-fixture.bundles/child.bundle.md](observations/document-writer-only/source/bundles/fixture/entry-fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/document-writer-only/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md](observations/document-writer-only/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md) | Actual emitted bundle |
| [observations/document-writer-only/source/child.md](observations/document-writer-only/source/child.md) | Public synthetic source |
| [observations/document-writer-only/source/entry.md](observations/document-writer-only/source/entry.md) | Public synthetic source |
| [observations/document-writer-only/source/profiles/current.md](observations/document-writer-only/source/profiles/current.md) | Public synthetic source |
| [observations/document-writer-only/source/profiles/fixture.md](observations/document-writer-only/source/profiles/fixture.md) | Public synthetic source |
| [observations/document-writer-only/source/profiles/production.md](observations/document-writer-only/source/profiles/production.md) | Public synthetic source |
| [observations/document-writer-only/stderr](observations/document-writer-only/stderr) | Actual compiler diagnostic stream |
| [observations/document-writer-only/stdout](observations/document-writer-only/stdout) | Actual compiler standard output |
| [observations/explicit-value-fragment/process.stderr](observations/explicit-value-fragment/process.stderr) | Captured process diagnostic stream |
| [observations/explicit-value-fragment/result.json](observations/explicit-value-fragment/result.json) | Evidence checks, hashes or expectations |
| [observations/explicit-value-fragment/source/bundles/fixture/entry-fixture.bundles/child.bundle.md](observations/explicit-value-fragment/source/bundles/fixture/entry-fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/explicit-value-fragment/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md](observations/explicit-value-fragment/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md) | Actual emitted bundle |
| [observations/explicit-value-fragment/source/child.md](observations/explicit-value-fragment/source/child.md) | Public synthetic source |
| [observations/explicit-value-fragment/source/entry.md](observations/explicit-value-fragment/source/entry.md) | Public synthetic source |
| [observations/explicit-value-fragment/source/profiles/fixture.md](observations/explicit-value-fragment/source/profiles/fixture.md) | Public synthetic source |
| [observations/explicit-value-fragment/source/profiles/production.md](observations/explicit-value-fragment/source/profiles/production.md) | Public synthetic source |
| [observations/explicit-value-fragment/stderr](observations/explicit-value-fragment/stderr) | Actual compiler diagnostic stream |
| [observations/explicit-value-fragment/stdout](observations/explicit-value-fragment/stdout) | Actual compiler standard output |
| [observations/fragment-value-owner/process.stderr](observations/fragment-value-owner/process.stderr) | Captured process diagnostic stream |
| [observations/fragment-value-owner/result.json](observations/fragment-value-owner/result.json) | Evidence checks, hashes or expectations |
| [observations/fragment-value-owner/source/bundles/fixture/entry-fixture.bundles/child.bundle.md](observations/fragment-value-owner/source/bundles/fixture/entry-fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/fragment-value-owner/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md](observations/fragment-value-owner/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md) | Actual emitted bundle |
| [observations/fragment-value-owner/source/child.md](observations/fragment-value-owner/source/child.md) | Public synthetic source |
| [observations/fragment-value-owner/source/entry.md](observations/fragment-value-owner/source/entry.md) | Public synthetic source |
| [observations/fragment-value-owner/source/profiles/fixture.md](observations/fragment-value-owner/source/profiles/fixture.md) | Public synthetic source |
| [observations/fragment-value-owner/source/profiles/production.md](observations/fragment-value-owner/source/profiles/production.md) | Public synthetic source |
| [observations/fragment-value-owner/stderr](observations/fragment-value-owner/stderr) | Actual compiler diagnostic stream |
| [observations/fragment-value-owner/stdout](observations/fragment-value-owner/stdout) | Actual compiler standard output |
| [observations/inactive-included-stub/process.stderr](observations/inactive-included-stub/process.stderr) | Captured process diagnostic stream |
| [observations/inactive-included-stub/result.json](observations/inactive-included-stub/result.json) | Evidence checks, hashes or expectations |
| [observations/inactive-included-stub/source/child.md](observations/inactive-included-stub/source/child.md) | Public synthetic source |
| [observations/inactive-included-stub/source/entry.md](observations/inactive-included-stub/source/entry.md) | Public synthetic source |
| [observations/inactive-included-stub/source/profiles/current.md](observations/inactive-included-stub/source/profiles/current.md) | Public synthetic source |
| [observations/inactive-included-stub/source/profiles/fixture.md](observations/inactive-included-stub/source/profiles/fixture.md) | Public synthetic source |
| [observations/inactive-included-stub/source/profiles/production.md](observations/inactive-included-stub/source/profiles/production.md) | Public synthetic source |
| [observations/inactive-included-stub/stderr](observations/inactive-included-stub/stderr) | Actual compiler diagnostic stream |
| [observations/inactive-included-stub/stdout](observations/inactive-included-stub/stdout) | Actual compiler standard output |
| [observations/matching-name-included-stub/process.stderr](observations/matching-name-included-stub/process.stderr) | Captured process diagnostic stream |
| [observations/matching-name-included-stub/result.json](observations/matching-name-included-stub/result.json) | Evidence checks, hashes or expectations |
| [observations/matching-name-included-stub/source/child.md](observations/matching-name-included-stub/source/child.md) | Public synthetic source |
| [observations/matching-name-included-stub/source/entry.md](observations/matching-name-included-stub/source/entry.md) | Public synthetic source |
| [observations/matching-name-included-stub/source/profiles/current.md](observations/matching-name-included-stub/source/profiles/current.md) | Public synthetic source |
| [observations/matching-name-included-stub/source/profiles/fixture.md](observations/matching-name-included-stub/source/profiles/fixture.md) | Public synthetic source |
| [observations/matching-name-included-stub/source/profiles/production.md](observations/matching-name-included-stub/source/profiles/production.md) | Public synthetic source |
| [observations/matching-name-included-stub/stderr](observations/matching-name-included-stub/stderr) | Actual compiler diagnostic stream |
| [observations/matching-name-included-stub/stdout](observations/matching-name-included-stub/stdout) | Actual compiler standard output |
| [observations/nested-fragment-key/process.stderr](observations/nested-fragment-key/process.stderr) | Captured process diagnostic stream |
| [observations/nested-fragment-key/result.json](observations/nested-fragment-key/result.json) | Evidence checks, hashes or expectations |
| [observations/nested-fragment-key/source/child.md](observations/nested-fragment-key/source/child.md) | Public synthetic source |
| [observations/nested-fragment-key/source/entry.md](observations/nested-fragment-key/source/entry.md) | Public synthetic source |
| [observations/nested-fragment-key/source/nested/fields.md](observations/nested-fragment-key/source/nested/fields.md) | Public synthetic source |
| [observations/nested-fragment-key/source/profiles/fixture.md](observations/nested-fragment-key/source/profiles/fixture.md) | Public synthetic source |
| [observations/nested-fragment-key/source/profiles/production.md](observations/nested-fragment-key/source/profiles/production.md) | Public synthetic source |
| [observations/nested-fragment-key/stderr](observations/nested-fragment-key/stderr) | Actual compiler diagnostic stream |
| [observations/nested-fragment-key/stdout](observations/nested-fragment-key/stdout) | Actual compiler standard output |
| [observations/nested-refusal/process.stderr](observations/nested-refusal/process.stderr) | Captured process diagnostic stream |
| [observations/nested-refusal/result.json](observations/nested-refusal/result.json) | Evidence checks, hashes or expectations |
| [observations/nested-refusal/source/child.md](observations/nested-refusal/source/child.md) | Public synthetic source |
| [observations/nested-refusal/source/entry.md](observations/nested-refusal/source/entry.md) | Public synthetic source |
| [observations/nested-refusal/source/harness-claude.md](observations/nested-refusal/source/harness-claude.md) | Public synthetic source |
| [observations/nested-refusal/source/harness-codex.md](observations/nested-refusal/source/harness-codex.md) | Public synthetic source |
| [observations/nested-refusal/source/harness.md](observations/nested-refusal/source/harness.md) | Public synthetic source |
| [observations/nested-refusal/source/profiles/fixture.md](observations/nested-refusal/source/profiles/fixture.md) | Public synthetic source |
| [observations/nested-refusal/source/profiles/production.md](observations/nested-refusal/source/profiles/production.md) | Public synthetic source |
| [observations/nested-refusal/source/shape-only.md](observations/nested-refusal/source/shape-only.md) | Public synthetic source |
| [observations/nested-refusal/stderr](observations/nested-refusal/stderr) | Actual compiler diagnostic stream |
| [observations/nested-refusal/stdout](observations/nested-refusal/stdout) | Actual compiler standard output |
| [observations/projection-without-run-map/process.stderr](observations/projection-without-run-map/process.stderr) | Captured process diagnostic stream |
| [observations/projection-without-run-map/result.json](observations/projection-without-run-map/result.json) | Evidence checks, hashes or expectations |
| [observations/projection-without-run-map/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md](observations/projection-without-run-map/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/projection-without-run-map/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](observations/projection-without-run-map/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual emitted bundle |
| [observations/projection-without-run-map/source/child.md](observations/projection-without-run-map/source/child.md) | Public synthetic source |
| [observations/projection-without-run-map/source/entry.md](observations/projection-without-run-map/source/entry.md) | Public synthetic source |
| [observations/projection-without-run-map/source/harness-claude.md](observations/projection-without-run-map/source/harness-claude.md) | Public synthetic source |
| [observations/projection-without-run-map/source/harness-codex.md](observations/projection-without-run-map/source/harness-codex.md) | Public synthetic source |
| [observations/projection-without-run-map/source/harness.md](observations/projection-without-run-map/source/harness.md) | Public synthetic source |
| [observations/projection-without-run-map/source/profiles/current.md](observations/projection-without-run-map/source/profiles/current.md) | Public synthetic source |
| [observations/projection-without-run-map/source/profiles/fixture.md](observations/projection-without-run-map/source/profiles/fixture.md) | Public synthetic source |
| [observations/projection-without-run-map/source/profiles/production.md](observations/projection-without-run-map/source/profiles/production.md) | Public synthetic source |
| [observations/projection-without-run-map/source/shape-only.md](observations/projection-without-run-map/source/shape-only.md) | Public synthetic source |
| [observations/projection-without-run-map/stderr](observations/projection-without-run-map/stderr) | Actual compiler diagnostic stream |
| [observations/projection-without-run-map/stdout](observations/projection-without-run-map/stdout) | Actual compiler standard output |
| [observations/shape-document-explicit/process.stderr](observations/shape-document-explicit/process.stderr) | Captured process diagnostic stream |
| [observations/shape-document-explicit/result.json](observations/shape-document-explicit/result.json) | Evidence checks, hashes or expectations |
| [observations/shape-document-explicit/source/child.md](observations/shape-document-explicit/source/child.md) | Public synthetic source |
| [observations/shape-document-explicit/source/entry.md](observations/shape-document-explicit/source/entry.md) | Public synthetic source |
| [observations/shape-document-explicit/source/profiles/fixture.md](observations/shape-document-explicit/source/profiles/fixture.md) | Public synthetic source |
| [observations/shape-document-explicit/source/profiles/production.md](observations/shape-document-explicit/source/profiles/production.md) | Public synthetic source |
| [observations/shape-document-explicit/stderr](observations/shape-document-explicit/stderr) | Actual compiler diagnostic stream |
| [observations/shape-document-explicit/stdout](observations/shape-document-explicit/stdout) | Actual compiler standard output |
| [observations/shape-document-omitted/process.stderr](observations/shape-document-omitted/process.stderr) | Captured process diagnostic stream |
| [observations/shape-document-omitted/result.json](observations/shape-document-omitted/result.json) | Evidence checks, hashes or expectations |
| [observations/shape-document-omitted/source/child.md](observations/shape-document-omitted/source/child.md) | Public synthetic source |
| [observations/shape-document-omitted/source/entry.md](observations/shape-document-omitted/source/entry.md) | Public synthetic source |
| [observations/shape-document-omitted/source/profiles/fixture.md](observations/shape-document-omitted/source/profiles/fixture.md) | Public synthetic source |
| [observations/shape-document-omitted/source/profiles/production.md](observations/shape-document-omitted/source/profiles/production.md) | Public synthetic source |
| [observations/shape-document-omitted/stderr](observations/shape-document-omitted/stderr) | Actual compiler diagnostic stream |
| [observations/shape-document-omitted/stdout](observations/shape-document-omitted/stdout) | Actual compiler standard output |
| [observations/shape-duplicate-key/process.stderr](observations/shape-duplicate-key/process.stderr) | Captured process diagnostic stream |
| [observations/shape-duplicate-key/result.json](observations/shape-duplicate-key/result.json) | Evidence checks, hashes or expectations |
| [observations/shape-duplicate-key/source/child.md](observations/shape-duplicate-key/source/child.md) | Public synthetic source |
| [observations/shape-duplicate-key/source/entry.md](observations/shape-duplicate-key/source/entry.md) | Public synthetic source |
| [observations/shape-duplicate-key/source/profiles/fixture.md](observations/shape-duplicate-key/source/profiles/fixture.md) | Public synthetic source |
| [observations/shape-duplicate-key/source/profiles/production.md](observations/shape-duplicate-key/source/profiles/production.md) | Public synthetic source |
| [observations/shape-duplicate-key/stderr](observations/shape-duplicate-key/stderr) | Actual compiler diagnostic stream |
| [observations/shape-duplicate-key/stdout](observations/shape-duplicate-key/stdout) | Actual compiler standard output |
| [observations/shape-legacy-list/process.stderr](observations/shape-legacy-list/process.stderr) | Captured process diagnostic stream |
| [observations/shape-legacy-list/result.json](observations/shape-legacy-list/result.json) | Evidence checks, hashes or expectations |
| [observations/shape-legacy-list/source/bundles/fixture/entry-selected.bundles/entry-selected.bundle.md](observations/shape-legacy-list/source/bundles/fixture/entry-selected.bundles/entry-selected.bundle.md) | Actual emitted bundle |
| [observations/shape-legacy-list/source/child.md](observations/shape-legacy-list/source/child.md) | Public synthetic source |
| [observations/shape-legacy-list/source/entry.md](observations/shape-legacy-list/source/entry.md) | Public synthetic source |
| [observations/shape-legacy-list/source/profiles/fixture.md](observations/shape-legacy-list/source/profiles/fixture.md) | Public synthetic source |
| [observations/shape-legacy-list/source/profiles/production.md](observations/shape-legacy-list/source/profiles/production.md) | Public synthetic source |
| [observations/shape-legacy-list/stderr](observations/shape-legacy-list/stderr) | Actual compiler diagnostic stream |
| [observations/shape-legacy-list/stdout](observations/shape-legacy-list/stdout) | Actual compiler standard output |
| [observations/shape-pairs-missing/process.stderr](observations/shape-pairs-missing/process.stderr) | Captured process diagnostic stream |
| [observations/shape-pairs-missing/result.json](observations/shape-pairs-missing/result.json) | Evidence checks, hashes or expectations |
| [observations/shape-pairs-missing/source/child.md](observations/shape-pairs-missing/source/child.md) | Public synthetic source |
| [observations/shape-pairs-missing/source/entry.md](observations/shape-pairs-missing/source/entry.md) | Public synthetic source |
| [observations/shape-pairs-missing/source/profiles/fixture.md](observations/shape-pairs-missing/source/profiles/fixture.md) | Public synthetic source |
| [observations/shape-pairs-missing/source/profiles/production.md](observations/shape-pairs-missing/source/profiles/production.md) | Public synthetic source |
| [observations/shape-pairs-missing/stderr](observations/shape-pairs-missing/stderr) | Actual compiler diagnostic stream |
| [observations/shape-pairs-missing/stdout](observations/shape-pairs-missing/stdout) | Actual compiler standard output |
| [observations/shape-pairs-scalar/process.stderr](observations/shape-pairs-scalar/process.stderr) | Captured process diagnostic stream |
| [observations/shape-pairs-scalar/result.json](observations/shape-pairs-scalar/result.json) | Evidence checks, hashes or expectations |
| [observations/shape-pairs-scalar/source/child.md](observations/shape-pairs-scalar/source/child.md) | Public synthetic source |
| [observations/shape-pairs-scalar/source/entry.md](observations/shape-pairs-scalar/source/entry.md) | Public synthetic source |
| [observations/shape-pairs-scalar/source/profiles/fixture.md](observations/shape-pairs-scalar/source/profiles/fixture.md) | Public synthetic source |
| [observations/shape-pairs-scalar/source/profiles/production.md](observations/shape-pairs-scalar/source/profiles/production.md) | Public synthetic source |
| [observations/shape-pairs-scalar/stderr](observations/shape-pairs-scalar/stderr) | Actual compiler diagnostic stream |
| [observations/shape-pairs-scalar/stdout](observations/shape-pairs-scalar/stdout) | Actual compiler standard output |
| [observations/shape-run-explicit/process.stderr](observations/shape-run-explicit/process.stderr) | Captured process diagnostic stream |
| [observations/shape-run-explicit/result.json](observations/shape-run-explicit/result.json) | Evidence checks, hashes or expectations |
| [observations/shape-run-explicit/source/child.md](observations/shape-run-explicit/source/child.md) | Public synthetic source |
| [observations/shape-run-explicit/source/entry.md](observations/shape-run-explicit/source/entry.md) | Public synthetic source |
| [observations/shape-run-explicit/source/profiles/fixture.md](observations/shape-run-explicit/source/profiles/fixture.md) | Public synthetic source |
| [observations/shape-run-explicit/source/profiles/production.md](observations/shape-run-explicit/source/profiles/production.md) | Public synthetic source |
| [observations/shape-run-explicit/stderr](observations/shape-run-explicit/stderr) | Actual compiler diagnostic stream |
| [observations/shape-run-explicit/stdout](observations/shape-run-explicit/stdout) | Actual compiler standard output |
| [observations/shape-scope-number/process.stderr](observations/shape-scope-number/process.stderr) | Captured process diagnostic stream |
| [observations/shape-scope-number/result.json](observations/shape-scope-number/result.json) | Evidence checks, hashes or expectations |
| [observations/shape-scope-number/source/child.md](observations/shape-scope-number/source/child.md) | Public synthetic source |
| [observations/shape-scope-number/source/entry.md](observations/shape-scope-number/source/entry.md) | Public synthetic source |
| [observations/shape-scope-number/source/profiles/fixture.md](observations/shape-scope-number/source/profiles/fixture.md) | Public synthetic source |
| [observations/shape-scope-number/source/profiles/production.md](observations/shape-scope-number/source/profiles/production.md) | Public synthetic source |
| [observations/shape-scope-number/stderr](observations/shape-scope-number/stderr) | Actual compiler diagnostic stream |
| [observations/shape-scope-number/stdout](observations/shape-scope-number/stdout) | Actual compiler standard output |
| [observations/shape-scope-unknown/process.stderr](observations/shape-scope-unknown/process.stderr) | Captured process diagnostic stream |
| [observations/shape-scope-unknown/result.json](observations/shape-scope-unknown/result.json) | Evidence checks, hashes or expectations |
| [observations/shape-scope-unknown/source/child.md](observations/shape-scope-unknown/source/child.md) | Public synthetic source |
| [observations/shape-scope-unknown/source/entry.md](observations/shape-scope-unknown/source/entry.md) | Public synthetic source |
| [observations/shape-scope-unknown/source/profiles/fixture.md](observations/shape-scope-unknown/source/profiles/fixture.md) | Public synthetic source |
| [observations/shape-scope-unknown/source/profiles/production.md](observations/shape-scope-unknown/source/profiles/production.md) | Public synthetic source |
| [observations/shape-scope-unknown/stderr](observations/shape-scope-unknown/stderr) | Actual compiler diagnostic stream |
| [observations/shape-scope-unknown/stdout](observations/shape-scope-unknown/stdout) | Actual compiler standard output |
| [observations/shape-unknown-key/process.stderr](observations/shape-unknown-key/process.stderr) | Captured process diagnostic stream |
| [observations/shape-unknown-key/result.json](observations/shape-unknown-key/result.json) | Evidence checks, hashes or expectations |
| [observations/shape-unknown-key/source/child.md](observations/shape-unknown-key/source/child.md) | Public synthetic source |
| [observations/shape-unknown-key/source/entry.md](observations/shape-unknown-key/source/entry.md) | Public synthetic source |
| [observations/shape-unknown-key/source/profiles/fixture.md](observations/shape-unknown-key/source/profiles/fixture.md) | Public synthetic source |
| [observations/shape-unknown-key/source/profiles/production.md](observations/shape-unknown-key/source/profiles/production.md) | Public synthetic source |
| [observations/shape-unknown-key/stderr](observations/shape-unknown-key/stderr) | Actual compiler diagnostic stream |
| [observations/shape-unknown-key/stdout](observations/shape-unknown-key/stdout) | Actual compiler standard output |
| [observations/stub-fixture/process.stderr](observations/stub-fixture/process.stderr) | Captured process diagnostic stream |
| [observations/stub-fixture/result.json](observations/stub-fixture/result.json) | Evidence checks, hashes or expectations |
| [observations/stub-fixture/source/bundles/fixture/entry-fixture.bundles/child.bundle.md](observations/stub-fixture/source/bundles/fixture/entry-fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/stub-fixture/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md](observations/stub-fixture/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md) | Actual emitted bundle |
| [observations/stub-fixture/source/child.md](observations/stub-fixture/source/child.md) | Public synthetic source |
| [observations/stub-fixture/source/entry.md](observations/stub-fixture/source/entry.md) | Public synthetic source |
| [observations/stub-fixture/source/profiles/fixture.md](observations/stub-fixture/source/profiles/fixture.md) | Public synthetic source |
| [observations/stub-fixture/source/profiles/production.md](observations/stub-fixture/source/profiles/production.md) | Public synthetic source |
| [observations/stub-fixture/stderr](observations/stub-fixture/stderr) | Actual compiler diagnostic stream |
| [observations/stub-fixture/stdout](observations/stub-fixture/stdout) | Actual compiler standard output |
| [observations/stub-production/process.stderr](observations/stub-production/process.stderr) | Captured process diagnostic stream |
| [observations/stub-production/result.json](observations/stub-production/result.json) | Evidence checks, hashes or expectations |
| [observations/stub-production/source/bundles/production/entry-production.bundles/child.bundle.md](observations/stub-production/source/bundles/production/entry-production.bundles/child.bundle.md) | Actual emitted bundle |
| [observations/stub-production/source/bundles/production/entry-production.bundles/entry-production.bundle.md](observations/stub-production/source/bundles/production/entry-production.bundles/entry-production.bundle.md) | Actual emitted bundle |
| [observations/stub-production/source/child.md](observations/stub-production/source/child.md) | Public synthetic source |
| [observations/stub-production/source/entry.md](observations/stub-production/source/entry.md) | Public synthetic source |
| [observations/stub-production/source/profiles/fixture.md](observations/stub-production/source/profiles/fixture.md) | Public synthetic source |
| [observations/stub-production/source/profiles/production.md](observations/stub-production/source/profiles/production.md) | Public synthetic source |
| [observations/stub-production/stderr](observations/stub-production/stderr) | Actual compiler diagnostic stream |
| [observations/stub-production/stdout](observations/stub-production/stdout) | Actual compiler standard output |
| [observations/writer-selected-over-default/process.stderr](observations/writer-selected-over-default/process.stderr) | Captured process diagnostic stream |
| [observations/writer-selected-over-default/result.json](observations/writer-selected-over-default/result.json) | Evidence checks, hashes or expectations |
| [observations/writer-selected-over-default/source/bundles/fixture/entry-production.bundles/entry-production.bundle.md](observations/writer-selected-over-default/source/bundles/fixture/entry-production.bundles/entry-production.bundle.md) | Actual emitted bundle |
| [observations/writer-selected-over-default/source/child.md](observations/writer-selected-over-default/source/child.md) | Public synthetic source |
| [observations/writer-selected-over-default/source/entry.md](observations/writer-selected-over-default/source/entry.md) | Public synthetic source |
| [observations/writer-selected-over-default/source/profiles/fixture.md](observations/writer-selected-over-default/source/profiles/fixture.md) | Public synthetic source |
| [observations/writer-selected-over-default/source/profiles/production.md](observations/writer-selected-over-default/source/profiles/production.md) | Public synthetic source |
| [observations/writer-selected-over-default/stderr](observations/writer-selected-over-default/stderr) | Actual compiler diagnostic stream |
| [observations/writer-selected-over-default/stdout](observations/writer-selected-over-default/stdout) | Actual compiler standard output |
| [observations.md](observations.md) | Every actual source and emitted bundle |
| [primitive-method-provenance.json](primitive-method-provenance.json) | Evidence checks, hashes or expectations |
| [primitive-reproduction/primitive-results.json](primitive-reproduction/primitive-results.json) | Evidence checks, hashes or expectations |
| [primitive-reproduction/proofs.py](primitive-reproduction/proofs.py) | Retained evidence method |
| [primitive-results.json](primitive-results.json) | Actual primitive observations and resolved out-of-domain probe |
| [proofs.py](proofs.py) | Accepted lexical, lookup and layer-owner probes |
| [reconstructed-failed-method-v2.py](reconstructed-failed-method-v2.py) | Retained evidence method |
| [reproduction/historical-hashes.json](reproduction/historical-hashes.json) | Evidence checks, hashes or expectations |
| [reproduction/methods.py](reproduction/methods.py) | Retained evidence method |
| [reproduction/observations/cached-explicit-stub/process.stderr](reproduction/observations/cached-explicit-stub/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/cached-explicit-stub/result.json](reproduction/observations/cached-explicit-stub/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/cached-explicit-stub/source/child.md](reproduction/observations/cached-explicit-stub/source/child.md) | Public synthetic source |
| [reproduction/observations/cached-explicit-stub/source/entry.md](reproduction/observations/cached-explicit-stub/source/entry.md) | Public synthetic source |
| [reproduction/observations/cached-explicit-stub/source/profiles/current.md](reproduction/observations/cached-explicit-stub/source/profiles/current.md) | Public synthetic source |
| [reproduction/observations/cached-explicit-stub/source/profiles/fixture.md](reproduction/observations/cached-explicit-stub/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/cached-explicit-stub/source/profiles/production.md](reproduction/observations/cached-explicit-stub/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/cached-explicit-stub/stderr](reproduction/observations/cached-explicit-stub/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/cached-explicit-stub/stdout](reproduction/observations/cached-explicit-stub/stdout) | Actual compiler standard output |
| [reproduction/observations/candidate-cached-run-activation/process.stderr](reproduction/observations/candidate-cached-run-activation/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/candidate-cached-run-activation/result.json](reproduction/observations/candidate-cached-run-activation/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/candidate-cached-run-activation/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](reproduction/observations/candidate-cached-run-activation/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-cached-run-activation/source/child.md](reproduction/observations/candidate-cached-run-activation/source/child.md) | Public synthetic source |
| [reproduction/observations/candidate-cached-run-activation/source/entry.md](reproduction/observations/candidate-cached-run-activation/source/entry.md) | Public synthetic source |
| [reproduction/observations/candidate-cached-run-activation/source/harness-claude.md](reproduction/observations/candidate-cached-run-activation/source/harness-claude.md) | Public synthetic source |
| [reproduction/observations/candidate-cached-run-activation/source/harness-codex.md](reproduction/observations/candidate-cached-run-activation/source/harness-codex.md) | Public synthetic source |
| [reproduction/observations/candidate-cached-run-activation/source/harness.md](reproduction/observations/candidate-cached-run-activation/source/harness.md) | Public synthetic source |
| [reproduction/observations/candidate-cached-run-activation/source/profiles/fixture.md](reproduction/observations/candidate-cached-run-activation/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/candidate-cached-run-activation/source/profiles/production.md](reproduction/observations/candidate-cached-run-activation/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/candidate-cached-run-activation/source/shape-only.md](reproduction/observations/candidate-cached-run-activation/source/shape-only.md) | Public synthetic source |
| [reproduction/observations/candidate-cached-run-activation/stderr](reproduction/observations/candidate-cached-run-activation/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/candidate-cached-run-activation/stdout](reproduction/observations/candidate-cached-run-activation/stdout) | Actual compiler standard output |
| [reproduction/observations/candidate-claude-fixture/process.stderr](reproduction/observations/candidate-claude-fixture/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/candidate-claude-fixture/result.json](reproduction/observations/candidate-claude-fixture/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/candidate-claude-fixture/source/bundles/fixture/entry-claude+fixture.bundles/child.bundle.md](reproduction/observations/candidate-claude-fixture/source/bundles/fixture/entry-claude+fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-claude-fixture/source/bundles/fixture/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md](reproduction/observations/candidate-claude-fixture/source/bundles/fixture/entry-claude+fixture.bundles/entry-claude+fixture.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-claude-fixture/source/child.md](reproduction/observations/candidate-claude-fixture/source/child.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-fixture/source/entry.md](reproduction/observations/candidate-claude-fixture/source/entry.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-fixture/source/harness-claude.md](reproduction/observations/candidate-claude-fixture/source/harness-claude.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-fixture/source/harness-codex.md](reproduction/observations/candidate-claude-fixture/source/harness-codex.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-fixture/source/harness.md](reproduction/observations/candidate-claude-fixture/source/harness.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-fixture/source/profiles/fixture.md](reproduction/observations/candidate-claude-fixture/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-fixture/source/profiles/production.md](reproduction/observations/candidate-claude-fixture/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-fixture/source/shape-only.md](reproduction/observations/candidate-claude-fixture/source/shape-only.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-fixture/stderr](reproduction/observations/candidate-claude-fixture/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/candidate-claude-fixture/stdout](reproduction/observations/candidate-claude-fixture/stdout) | Actual compiler standard output |
| [reproduction/observations/candidate-claude-production/process.stderr](reproduction/observations/candidate-claude-production/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/candidate-claude-production/result.json](reproduction/observations/candidate-claude-production/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/candidate-claude-production/source/bundles/production/entry-claude+production.bundles/child.bundle.md](reproduction/observations/candidate-claude-production/source/bundles/production/entry-claude+production.bundles/child.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-claude-production/source/bundles/production/entry-claude+production.bundles/entry-claude+production.bundle.md](reproduction/observations/candidate-claude-production/source/bundles/production/entry-claude+production.bundles/entry-claude+production.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-claude-production/source/child.md](reproduction/observations/candidate-claude-production/source/child.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-production/source/entry.md](reproduction/observations/candidate-claude-production/source/entry.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-production/source/harness-claude.md](reproduction/observations/candidate-claude-production/source/harness-claude.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-production/source/harness-codex.md](reproduction/observations/candidate-claude-production/source/harness-codex.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-production/source/harness.md](reproduction/observations/candidate-claude-production/source/harness.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-production/source/profiles/fixture.md](reproduction/observations/candidate-claude-production/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-production/source/profiles/production.md](reproduction/observations/candidate-claude-production/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-production/source/shape-only.md](reproduction/observations/candidate-claude-production/source/shape-only.md) | Public synthetic source |
| [reproduction/observations/candidate-claude-production/stderr](reproduction/observations/candidate-claude-production/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/candidate-claude-production/stdout](reproduction/observations/candidate-claude-production/stdout) | Actual compiler standard output |
| [reproduction/observations/candidate-codex-fixture/process.stderr](reproduction/observations/candidate-codex-fixture/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/candidate-codex-fixture/result.json](reproduction/observations/candidate-codex-fixture/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/candidate-codex-fixture/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md](reproduction/observations/candidate-codex-fixture/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-codex-fixture/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](reproduction/observations/candidate-codex-fixture/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-codex-fixture/source/child.md](reproduction/observations/candidate-codex-fixture/source/child.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-fixture/source/entry.md](reproduction/observations/candidate-codex-fixture/source/entry.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-fixture/source/harness-claude.md](reproduction/observations/candidate-codex-fixture/source/harness-claude.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-fixture/source/harness-codex.md](reproduction/observations/candidate-codex-fixture/source/harness-codex.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-fixture/source/harness.md](reproduction/observations/candidate-codex-fixture/source/harness.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-fixture/source/profiles/fixture.md](reproduction/observations/candidate-codex-fixture/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-fixture/source/profiles/production.md](reproduction/observations/candidate-codex-fixture/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-fixture/source/shape-only.md](reproduction/observations/candidate-codex-fixture/source/shape-only.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-fixture/stderr](reproduction/observations/candidate-codex-fixture/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/candidate-codex-fixture/stdout](reproduction/observations/candidate-codex-fixture/stdout) | Actual compiler standard output |
| [reproduction/observations/candidate-codex-production/process.stderr](reproduction/observations/candidate-codex-production/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/candidate-codex-production/result.json](reproduction/observations/candidate-codex-production/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/candidate-codex-production/source/bundles/production/entry-codex+production.bundles/child.bundle.md](reproduction/observations/candidate-codex-production/source/bundles/production/entry-codex+production.bundles/child.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-codex-production/source/bundles/production/entry-codex+production.bundles/entry-codex+production.bundle.md](reproduction/observations/candidate-codex-production/source/bundles/production/entry-codex+production.bundles/entry-codex+production.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-codex-production/source/child.md](reproduction/observations/candidate-codex-production/source/child.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-production/source/entry.md](reproduction/observations/candidate-codex-production/source/entry.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-production/source/harness-claude.md](reproduction/observations/candidate-codex-production/source/harness-claude.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-production/source/harness-codex.md](reproduction/observations/candidate-codex-production/source/harness-codex.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-production/source/harness.md](reproduction/observations/candidate-codex-production/source/harness.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-production/source/profiles/fixture.md](reproduction/observations/candidate-codex-production/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-production/source/profiles/production.md](reproduction/observations/candidate-codex-production/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-production/source/shape-only.md](reproduction/observations/candidate-codex-production/source/shape-only.md) | Public synthetic source |
| [reproduction/observations/candidate-codex-production/stderr](reproduction/observations/candidate-codex-production/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/candidate-codex-production/stdout](reproduction/observations/candidate-codex-production/stdout) | Actual compiler standard output |
| [reproduction/observations/candidate-conflicting-profile/process.stderr](reproduction/observations/candidate-conflicting-profile/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/candidate-conflicting-profile/result.json](reproduction/observations/candidate-conflicting-profile/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/candidate-conflicting-profile/source/child.md](reproduction/observations/candidate-conflicting-profile/source/child.md) | Public synthetic source |
| [reproduction/observations/candidate-conflicting-profile/source/entry.md](reproduction/observations/candidate-conflicting-profile/source/entry.md) | Public synthetic source |
| [reproduction/observations/candidate-conflicting-profile/source/harness-claude.md](reproduction/observations/candidate-conflicting-profile/source/harness-claude.md) | Public synthetic source |
| [reproduction/observations/candidate-conflicting-profile/source/harness-codex.md](reproduction/observations/candidate-conflicting-profile/source/harness-codex.md) | Public synthetic source |
| [reproduction/observations/candidate-conflicting-profile/source/harness.md](reproduction/observations/candidate-conflicting-profile/source/harness.md) | Public synthetic source |
| [reproduction/observations/candidate-conflicting-profile/source/profiles/fixture.md](reproduction/observations/candidate-conflicting-profile/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/candidate-conflicting-profile/source/profiles/production.md](reproduction/observations/candidate-conflicting-profile/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/candidate-conflicting-profile/source/shape-only.md](reproduction/observations/candidate-conflicting-profile/source/shape-only.md) | Public synthetic source |
| [reproduction/observations/candidate-conflicting-profile/stderr](reproduction/observations/candidate-conflicting-profile/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/candidate-conflicting-profile/stdout](reproduction/observations/candidate-conflicting-profile/stdout) | Actual compiler standard output |
| [reproduction/observations/candidate-missing-profile-v2/process.stderr](reproduction/observations/candidate-missing-profile-v2/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/candidate-missing-profile-v2/result.json](reproduction/observations/candidate-missing-profile-v2/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/candidate-missing-profile-v2/source/child.md](reproduction/observations/candidate-missing-profile-v2/source/child.md) | Public synthetic source |
| [reproduction/observations/candidate-missing-profile-v2/source/entry.md](reproduction/observations/candidate-missing-profile-v2/source/entry.md) | Public synthetic source |
| [reproduction/observations/candidate-missing-profile-v2/source/harness-claude.md](reproduction/observations/candidate-missing-profile-v2/source/harness-claude.md) | Public synthetic source |
| [reproduction/observations/candidate-missing-profile-v2/source/harness-codex.md](reproduction/observations/candidate-missing-profile-v2/source/harness-codex.md) | Public synthetic source |
| [reproduction/observations/candidate-missing-profile-v2/source/harness.md](reproduction/observations/candidate-missing-profile-v2/source/harness.md) | Public synthetic source |
| [reproduction/observations/candidate-missing-profile-v2/source/profiles/current.md](reproduction/observations/candidate-missing-profile-v2/source/profiles/current.md) | Public synthetic source |
| [reproduction/observations/candidate-missing-profile-v2/source/profiles/fixture.md](reproduction/observations/candidate-missing-profile-v2/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/candidate-missing-profile-v2/source/profiles/production.md](reproduction/observations/candidate-missing-profile-v2/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/candidate-missing-profile-v2/source/shape-only.md](reproduction/observations/candidate-missing-profile-v2/source/shape-only.md) | Public synthetic source |
| [reproduction/observations/candidate-missing-profile-v2/stderr](reproduction/observations/candidate-missing-profile-v2/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/candidate-missing-profile-v2/stdout](reproduction/observations/candidate-missing-profile-v2/stdout) | Actual compiler standard output |
| [reproduction/observations/candidate-nested-run-inactive/process.stderr](reproduction/observations/candidate-nested-run-inactive/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/candidate-nested-run-inactive/result.json](reproduction/observations/candidate-nested-run-inactive/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/candidate-nested-run-inactive/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](reproduction/observations/candidate-nested-run-inactive/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-nested-run-inactive/source/child.md](reproduction/observations/candidate-nested-run-inactive/source/child.md) | Public synthetic source |
| [reproduction/observations/candidate-nested-run-inactive/source/entry.md](reproduction/observations/candidate-nested-run-inactive/source/entry.md) | Public synthetic source |
| [reproduction/observations/candidate-nested-run-inactive/source/harness-claude.md](reproduction/observations/candidate-nested-run-inactive/source/harness-claude.md) | Public synthetic source |
| [reproduction/observations/candidate-nested-run-inactive/source/harness-codex.md](reproduction/observations/candidate-nested-run-inactive/source/harness-codex.md) | Public synthetic source |
| [reproduction/observations/candidate-nested-run-inactive/source/harness.md](reproduction/observations/candidate-nested-run-inactive/source/harness.md) | Public synthetic source |
| [reproduction/observations/candidate-nested-run-inactive/source/profiles/fixture.md](reproduction/observations/candidate-nested-run-inactive/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/candidate-nested-run-inactive/source/profiles/production.md](reproduction/observations/candidate-nested-run-inactive/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/candidate-nested-run-inactive/source/shape-only.md](reproduction/observations/candidate-nested-run-inactive/source/shape-only.md) | Public synthetic source |
| [reproduction/observations/candidate-nested-run-inactive/stderr](reproduction/observations/candidate-nested-run-inactive/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/candidate-nested-run-inactive/stdout](reproduction/observations/candidate-nested-run-inactive/stdout) | Actual compiler standard output |
| [reproduction/observations/candidate-transitive-reach-v2/process.stderr](reproduction/observations/candidate-transitive-reach-v2/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/candidate-transitive-reach-v2/result.json](reproduction/observations/candidate-transitive-reach-v2/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md](reproduction/observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](reproduction/observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/grandchild.bundle.md](reproduction/observations/candidate-transitive-reach-v2/source/bundles/fixture/entry-codex+fixture.bundles/grandchild.bundle.md) | Actual emitted bundle |
| [reproduction/observations/candidate-transitive-reach-v2/source/child.md](reproduction/observations/candidate-transitive-reach-v2/source/child.md) | Public synthetic source |
| [reproduction/observations/candidate-transitive-reach-v2/source/entry.md](reproduction/observations/candidate-transitive-reach-v2/source/entry.md) | Public synthetic source |
| [reproduction/observations/candidate-transitive-reach-v2/source/grandchild.md](reproduction/observations/candidate-transitive-reach-v2/source/grandchild.md) | Public synthetic source |
| [reproduction/observations/candidate-transitive-reach-v2/source/harness-claude.md](reproduction/observations/candidate-transitive-reach-v2/source/harness-claude.md) | Public synthetic source |
| [reproduction/observations/candidate-transitive-reach-v2/source/harness-codex.md](reproduction/observations/candidate-transitive-reach-v2/source/harness-codex.md) | Public synthetic source |
| [reproduction/observations/candidate-transitive-reach-v2/source/harness.md](reproduction/observations/candidate-transitive-reach-v2/source/harness.md) | Public synthetic source |
| [reproduction/observations/candidate-transitive-reach-v2/source/profiles/fixture.md](reproduction/observations/candidate-transitive-reach-v2/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/candidate-transitive-reach-v2/source/profiles/production.md](reproduction/observations/candidate-transitive-reach-v2/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/candidate-transitive-reach-v2/source/shape-only.md](reproduction/observations/candidate-transitive-reach-v2/source/shape-only.md) | Public synthetic source |
| [reproduction/observations/candidate-transitive-reach-v2/stderr](reproduction/observations/candidate-transitive-reach-v2/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/candidate-transitive-reach-v2/stdout](reproduction/observations/candidate-transitive-reach-v2/stdout) | Actual compiler standard output |
| [reproduction/observations/document-writer-only/process.stderr](reproduction/observations/document-writer-only/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/document-writer-only/result.json](reproduction/observations/document-writer-only/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/document-writer-only/source/bundles/fixture/entry-fixture.bundles/child.bundle.md](reproduction/observations/document-writer-only/source/bundles/fixture/entry-fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [reproduction/observations/document-writer-only/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md](reproduction/observations/document-writer-only/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md) | Actual emitted bundle |
| [reproduction/observations/document-writer-only/source/child.md](reproduction/observations/document-writer-only/source/child.md) | Public synthetic source |
| [reproduction/observations/document-writer-only/source/entry.md](reproduction/observations/document-writer-only/source/entry.md) | Public synthetic source |
| [reproduction/observations/document-writer-only/source/profiles/current.md](reproduction/observations/document-writer-only/source/profiles/current.md) | Public synthetic source |
| [reproduction/observations/document-writer-only/source/profiles/fixture.md](reproduction/observations/document-writer-only/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/document-writer-only/source/profiles/production.md](reproduction/observations/document-writer-only/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/document-writer-only/stderr](reproduction/observations/document-writer-only/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/document-writer-only/stdout](reproduction/observations/document-writer-only/stdout) | Actual compiler standard output |
| [reproduction/observations/explicit-value-fragment/process.stderr](reproduction/observations/explicit-value-fragment/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/explicit-value-fragment/result.json](reproduction/observations/explicit-value-fragment/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/explicit-value-fragment/source/bundles/fixture/entry-fixture.bundles/child.bundle.md](reproduction/observations/explicit-value-fragment/source/bundles/fixture/entry-fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [reproduction/observations/explicit-value-fragment/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md](reproduction/observations/explicit-value-fragment/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md) | Actual emitted bundle |
| [reproduction/observations/explicit-value-fragment/source/child.md](reproduction/observations/explicit-value-fragment/source/child.md) | Public synthetic source |
| [reproduction/observations/explicit-value-fragment/source/entry.md](reproduction/observations/explicit-value-fragment/source/entry.md) | Public synthetic source |
| [reproduction/observations/explicit-value-fragment/source/profiles/fixture.md](reproduction/observations/explicit-value-fragment/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/explicit-value-fragment/source/profiles/production.md](reproduction/observations/explicit-value-fragment/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/explicit-value-fragment/stderr](reproduction/observations/explicit-value-fragment/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/explicit-value-fragment/stdout](reproduction/observations/explicit-value-fragment/stdout) | Actual compiler standard output |
| [reproduction/observations/fragment-value-owner/process.stderr](reproduction/observations/fragment-value-owner/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/fragment-value-owner/result.json](reproduction/observations/fragment-value-owner/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/fragment-value-owner/source/bundles/fixture/entry-fixture.bundles/child.bundle.md](reproduction/observations/fragment-value-owner/source/bundles/fixture/entry-fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [reproduction/observations/fragment-value-owner/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md](reproduction/observations/fragment-value-owner/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md) | Actual emitted bundle |
| [reproduction/observations/fragment-value-owner/source/child.md](reproduction/observations/fragment-value-owner/source/child.md) | Public synthetic source |
| [reproduction/observations/fragment-value-owner/source/entry.md](reproduction/observations/fragment-value-owner/source/entry.md) | Public synthetic source |
| [reproduction/observations/fragment-value-owner/source/profiles/fixture.md](reproduction/observations/fragment-value-owner/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/fragment-value-owner/source/profiles/production.md](reproduction/observations/fragment-value-owner/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/fragment-value-owner/stderr](reproduction/observations/fragment-value-owner/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/fragment-value-owner/stdout](reproduction/observations/fragment-value-owner/stdout) | Actual compiler standard output |
| [reproduction/observations/inactive-included-stub/process.stderr](reproduction/observations/inactive-included-stub/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/inactive-included-stub/result.json](reproduction/observations/inactive-included-stub/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/inactive-included-stub/source/child.md](reproduction/observations/inactive-included-stub/source/child.md) | Public synthetic source |
| [reproduction/observations/inactive-included-stub/source/entry.md](reproduction/observations/inactive-included-stub/source/entry.md) | Public synthetic source |
| [reproduction/observations/inactive-included-stub/source/profiles/current.md](reproduction/observations/inactive-included-stub/source/profiles/current.md) | Public synthetic source |
| [reproduction/observations/inactive-included-stub/source/profiles/fixture.md](reproduction/observations/inactive-included-stub/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/inactive-included-stub/source/profiles/production.md](reproduction/observations/inactive-included-stub/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/inactive-included-stub/stderr](reproduction/observations/inactive-included-stub/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/inactive-included-stub/stdout](reproduction/observations/inactive-included-stub/stdout) | Actual compiler standard output |
| [reproduction/observations/matching-name-included-stub/process.stderr](reproduction/observations/matching-name-included-stub/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/matching-name-included-stub/result.json](reproduction/observations/matching-name-included-stub/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/matching-name-included-stub/source/child.md](reproduction/observations/matching-name-included-stub/source/child.md) | Public synthetic source |
| [reproduction/observations/matching-name-included-stub/source/entry.md](reproduction/observations/matching-name-included-stub/source/entry.md) | Public synthetic source |
| [reproduction/observations/matching-name-included-stub/source/profiles/current.md](reproduction/observations/matching-name-included-stub/source/profiles/current.md) | Public synthetic source |
| [reproduction/observations/matching-name-included-stub/source/profiles/fixture.md](reproduction/observations/matching-name-included-stub/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/matching-name-included-stub/source/profiles/production.md](reproduction/observations/matching-name-included-stub/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/matching-name-included-stub/stderr](reproduction/observations/matching-name-included-stub/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/matching-name-included-stub/stdout](reproduction/observations/matching-name-included-stub/stdout) | Actual compiler standard output |
| [reproduction/observations/nested-fragment-key/process.stderr](reproduction/observations/nested-fragment-key/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/nested-fragment-key/result.json](reproduction/observations/nested-fragment-key/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/nested-fragment-key/source/child.md](reproduction/observations/nested-fragment-key/source/child.md) | Public synthetic source |
| [reproduction/observations/nested-fragment-key/source/entry.md](reproduction/observations/nested-fragment-key/source/entry.md) | Public synthetic source |
| [reproduction/observations/nested-fragment-key/source/nested/fields.md](reproduction/observations/nested-fragment-key/source/nested/fields.md) | Public synthetic source |
| [reproduction/observations/nested-fragment-key/source/profiles/fixture.md](reproduction/observations/nested-fragment-key/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/nested-fragment-key/source/profiles/production.md](reproduction/observations/nested-fragment-key/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/nested-fragment-key/stderr](reproduction/observations/nested-fragment-key/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/nested-fragment-key/stdout](reproduction/observations/nested-fragment-key/stdout) | Actual compiler standard output |
| [reproduction/observations/nested-refusal/process.stderr](reproduction/observations/nested-refusal/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/nested-refusal/result.json](reproduction/observations/nested-refusal/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/nested-refusal/source/child.md](reproduction/observations/nested-refusal/source/child.md) | Public synthetic source |
| [reproduction/observations/nested-refusal/source/entry.md](reproduction/observations/nested-refusal/source/entry.md) | Public synthetic source |
| [reproduction/observations/nested-refusal/source/harness-claude.md](reproduction/observations/nested-refusal/source/harness-claude.md) | Public synthetic source |
| [reproduction/observations/nested-refusal/source/harness-codex.md](reproduction/observations/nested-refusal/source/harness-codex.md) | Public synthetic source |
| [reproduction/observations/nested-refusal/source/harness.md](reproduction/observations/nested-refusal/source/harness.md) | Public synthetic source |
| [reproduction/observations/nested-refusal/source/profiles/fixture.md](reproduction/observations/nested-refusal/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/nested-refusal/source/profiles/production.md](reproduction/observations/nested-refusal/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/nested-refusal/source/shape-only.md](reproduction/observations/nested-refusal/source/shape-only.md) | Public synthetic source |
| [reproduction/observations/nested-refusal/stderr](reproduction/observations/nested-refusal/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/nested-refusal/stdout](reproduction/observations/nested-refusal/stdout) | Actual compiler standard output |
| [reproduction/observations/projection-without-run-map/process.stderr](reproduction/observations/projection-without-run-map/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/projection-without-run-map/result.json](reproduction/observations/projection-without-run-map/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/projection-without-run-map/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md](reproduction/observations/projection-without-run-map/source/bundles/fixture/entry-codex+fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [reproduction/observations/projection-without-run-map/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md](reproduction/observations/projection-without-run-map/source/bundles/fixture/entry-codex+fixture.bundles/entry-codex+fixture.bundle.md) | Actual emitted bundle |
| [reproduction/observations/projection-without-run-map/source/child.md](reproduction/observations/projection-without-run-map/source/child.md) | Public synthetic source |
| [reproduction/observations/projection-without-run-map/source/entry.md](reproduction/observations/projection-without-run-map/source/entry.md) | Public synthetic source |
| [reproduction/observations/projection-without-run-map/source/harness-claude.md](reproduction/observations/projection-without-run-map/source/harness-claude.md) | Public synthetic source |
| [reproduction/observations/projection-without-run-map/source/harness-codex.md](reproduction/observations/projection-without-run-map/source/harness-codex.md) | Public synthetic source |
| [reproduction/observations/projection-without-run-map/source/harness.md](reproduction/observations/projection-without-run-map/source/harness.md) | Public synthetic source |
| [reproduction/observations/projection-without-run-map/source/profiles/current.md](reproduction/observations/projection-without-run-map/source/profiles/current.md) | Public synthetic source |
| [reproduction/observations/projection-without-run-map/source/profiles/fixture.md](reproduction/observations/projection-without-run-map/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/projection-without-run-map/source/profiles/production.md](reproduction/observations/projection-without-run-map/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/projection-without-run-map/source/shape-only.md](reproduction/observations/projection-without-run-map/source/shape-only.md) | Public synthetic source |
| [reproduction/observations/projection-without-run-map/stderr](reproduction/observations/projection-without-run-map/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/projection-without-run-map/stdout](reproduction/observations/projection-without-run-map/stdout) | Actual compiler standard output |
| [reproduction/observations/shape-document-explicit/process.stderr](reproduction/observations/shape-document-explicit/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/shape-document-explicit/result.json](reproduction/observations/shape-document-explicit/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/shape-document-explicit/source/child.md](reproduction/observations/shape-document-explicit/source/child.md) | Public synthetic source |
| [reproduction/observations/shape-document-explicit/source/entry.md](reproduction/observations/shape-document-explicit/source/entry.md) | Public synthetic source |
| [reproduction/observations/shape-document-explicit/source/profiles/fixture.md](reproduction/observations/shape-document-explicit/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/shape-document-explicit/source/profiles/production.md](reproduction/observations/shape-document-explicit/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/shape-document-explicit/stderr](reproduction/observations/shape-document-explicit/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/shape-document-explicit/stdout](reproduction/observations/shape-document-explicit/stdout) | Actual compiler standard output |
| [reproduction/observations/shape-document-omitted/process.stderr](reproduction/observations/shape-document-omitted/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/shape-document-omitted/result.json](reproduction/observations/shape-document-omitted/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/shape-document-omitted/source/child.md](reproduction/observations/shape-document-omitted/source/child.md) | Public synthetic source |
| [reproduction/observations/shape-document-omitted/source/entry.md](reproduction/observations/shape-document-omitted/source/entry.md) | Public synthetic source |
| [reproduction/observations/shape-document-omitted/source/profiles/fixture.md](reproduction/observations/shape-document-omitted/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/shape-document-omitted/source/profiles/production.md](reproduction/observations/shape-document-omitted/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/shape-document-omitted/stderr](reproduction/observations/shape-document-omitted/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/shape-document-omitted/stdout](reproduction/observations/shape-document-omitted/stdout) | Actual compiler standard output |
| [reproduction/observations/shape-duplicate-key/process.stderr](reproduction/observations/shape-duplicate-key/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/shape-duplicate-key/result.json](reproduction/observations/shape-duplicate-key/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/shape-duplicate-key/source/child.md](reproduction/observations/shape-duplicate-key/source/child.md) | Public synthetic source |
| [reproduction/observations/shape-duplicate-key/source/entry.md](reproduction/observations/shape-duplicate-key/source/entry.md) | Public synthetic source |
| [reproduction/observations/shape-duplicate-key/source/profiles/fixture.md](reproduction/observations/shape-duplicate-key/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/shape-duplicate-key/source/profiles/production.md](reproduction/observations/shape-duplicate-key/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/shape-duplicate-key/stderr](reproduction/observations/shape-duplicate-key/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/shape-duplicate-key/stdout](reproduction/observations/shape-duplicate-key/stdout) | Actual compiler standard output |
| [reproduction/observations/shape-legacy-list/process.stderr](reproduction/observations/shape-legacy-list/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/shape-legacy-list/result.json](reproduction/observations/shape-legacy-list/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/shape-legacy-list/source/bundles/fixture/entry-selected.bundles/entry-selected.bundle.md](reproduction/observations/shape-legacy-list/source/bundles/fixture/entry-selected.bundles/entry-selected.bundle.md) | Actual emitted bundle |
| [reproduction/observations/shape-legacy-list/source/child.md](reproduction/observations/shape-legacy-list/source/child.md) | Public synthetic source |
| [reproduction/observations/shape-legacy-list/source/entry.md](reproduction/observations/shape-legacy-list/source/entry.md) | Public synthetic source |
| [reproduction/observations/shape-legacy-list/source/profiles/fixture.md](reproduction/observations/shape-legacy-list/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/shape-legacy-list/source/profiles/production.md](reproduction/observations/shape-legacy-list/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/shape-legacy-list/stderr](reproduction/observations/shape-legacy-list/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/shape-legacy-list/stdout](reproduction/observations/shape-legacy-list/stdout) | Actual compiler standard output |
| [reproduction/observations/shape-pairs-missing/process.stderr](reproduction/observations/shape-pairs-missing/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/shape-pairs-missing/result.json](reproduction/observations/shape-pairs-missing/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/shape-pairs-missing/source/child.md](reproduction/observations/shape-pairs-missing/source/child.md) | Public synthetic source |
| [reproduction/observations/shape-pairs-missing/source/entry.md](reproduction/observations/shape-pairs-missing/source/entry.md) | Public synthetic source |
| [reproduction/observations/shape-pairs-missing/source/profiles/fixture.md](reproduction/observations/shape-pairs-missing/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/shape-pairs-missing/source/profiles/production.md](reproduction/observations/shape-pairs-missing/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/shape-pairs-missing/stderr](reproduction/observations/shape-pairs-missing/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/shape-pairs-missing/stdout](reproduction/observations/shape-pairs-missing/stdout) | Actual compiler standard output |
| [reproduction/observations/shape-pairs-scalar/process.stderr](reproduction/observations/shape-pairs-scalar/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/shape-pairs-scalar/result.json](reproduction/observations/shape-pairs-scalar/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/shape-pairs-scalar/source/child.md](reproduction/observations/shape-pairs-scalar/source/child.md) | Public synthetic source |
| [reproduction/observations/shape-pairs-scalar/source/entry.md](reproduction/observations/shape-pairs-scalar/source/entry.md) | Public synthetic source |
| [reproduction/observations/shape-pairs-scalar/source/profiles/fixture.md](reproduction/observations/shape-pairs-scalar/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/shape-pairs-scalar/source/profiles/production.md](reproduction/observations/shape-pairs-scalar/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/shape-pairs-scalar/stderr](reproduction/observations/shape-pairs-scalar/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/shape-pairs-scalar/stdout](reproduction/observations/shape-pairs-scalar/stdout) | Actual compiler standard output |
| [reproduction/observations/shape-run-explicit/process.stderr](reproduction/observations/shape-run-explicit/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/shape-run-explicit/result.json](reproduction/observations/shape-run-explicit/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/shape-run-explicit/source/child.md](reproduction/observations/shape-run-explicit/source/child.md) | Public synthetic source |
| [reproduction/observations/shape-run-explicit/source/entry.md](reproduction/observations/shape-run-explicit/source/entry.md) | Public synthetic source |
| [reproduction/observations/shape-run-explicit/source/profiles/fixture.md](reproduction/observations/shape-run-explicit/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/shape-run-explicit/source/profiles/production.md](reproduction/observations/shape-run-explicit/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/shape-run-explicit/stderr](reproduction/observations/shape-run-explicit/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/shape-run-explicit/stdout](reproduction/observations/shape-run-explicit/stdout) | Actual compiler standard output |
| [reproduction/observations/shape-scope-number/process.stderr](reproduction/observations/shape-scope-number/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/shape-scope-number/result.json](reproduction/observations/shape-scope-number/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/shape-scope-number/source/child.md](reproduction/observations/shape-scope-number/source/child.md) | Public synthetic source |
| [reproduction/observations/shape-scope-number/source/entry.md](reproduction/observations/shape-scope-number/source/entry.md) | Public synthetic source |
| [reproduction/observations/shape-scope-number/source/profiles/fixture.md](reproduction/observations/shape-scope-number/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/shape-scope-number/source/profiles/production.md](reproduction/observations/shape-scope-number/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/shape-scope-number/stderr](reproduction/observations/shape-scope-number/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/shape-scope-number/stdout](reproduction/observations/shape-scope-number/stdout) | Actual compiler standard output |
| [reproduction/observations/shape-scope-unknown/process.stderr](reproduction/observations/shape-scope-unknown/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/shape-scope-unknown/result.json](reproduction/observations/shape-scope-unknown/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/shape-scope-unknown/source/child.md](reproduction/observations/shape-scope-unknown/source/child.md) | Public synthetic source |
| [reproduction/observations/shape-scope-unknown/source/entry.md](reproduction/observations/shape-scope-unknown/source/entry.md) | Public synthetic source |
| [reproduction/observations/shape-scope-unknown/source/profiles/fixture.md](reproduction/observations/shape-scope-unknown/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/shape-scope-unknown/source/profiles/production.md](reproduction/observations/shape-scope-unknown/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/shape-scope-unknown/stderr](reproduction/observations/shape-scope-unknown/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/shape-scope-unknown/stdout](reproduction/observations/shape-scope-unknown/stdout) | Actual compiler standard output |
| [reproduction/observations/shape-unknown-key/process.stderr](reproduction/observations/shape-unknown-key/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/shape-unknown-key/result.json](reproduction/observations/shape-unknown-key/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/shape-unknown-key/source/child.md](reproduction/observations/shape-unknown-key/source/child.md) | Public synthetic source |
| [reproduction/observations/shape-unknown-key/source/entry.md](reproduction/observations/shape-unknown-key/source/entry.md) | Public synthetic source |
| [reproduction/observations/shape-unknown-key/source/profiles/fixture.md](reproduction/observations/shape-unknown-key/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/shape-unknown-key/source/profiles/production.md](reproduction/observations/shape-unknown-key/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/shape-unknown-key/stderr](reproduction/observations/shape-unknown-key/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/shape-unknown-key/stdout](reproduction/observations/shape-unknown-key/stdout) | Actual compiler standard output |
| [reproduction/observations/stub-fixture/process.stderr](reproduction/observations/stub-fixture/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/stub-fixture/result.json](reproduction/observations/stub-fixture/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/stub-fixture/source/bundles/fixture/entry-fixture.bundles/child.bundle.md](reproduction/observations/stub-fixture/source/bundles/fixture/entry-fixture.bundles/child.bundle.md) | Actual emitted bundle |
| [reproduction/observations/stub-fixture/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md](reproduction/observations/stub-fixture/source/bundles/fixture/entry-fixture.bundles/entry-fixture.bundle.md) | Actual emitted bundle |
| [reproduction/observations/stub-fixture/source/child.md](reproduction/observations/stub-fixture/source/child.md) | Public synthetic source |
| [reproduction/observations/stub-fixture/source/entry.md](reproduction/observations/stub-fixture/source/entry.md) | Public synthetic source |
| [reproduction/observations/stub-fixture/source/profiles/fixture.md](reproduction/observations/stub-fixture/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/stub-fixture/source/profiles/production.md](reproduction/observations/stub-fixture/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/stub-fixture/stderr](reproduction/observations/stub-fixture/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/stub-fixture/stdout](reproduction/observations/stub-fixture/stdout) | Actual compiler standard output |
| [reproduction/observations/stub-production/process.stderr](reproduction/observations/stub-production/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/stub-production/result.json](reproduction/observations/stub-production/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/stub-production/source/bundles/production/entry-production.bundles/child.bundle.md](reproduction/observations/stub-production/source/bundles/production/entry-production.bundles/child.bundle.md) | Actual emitted bundle |
| [reproduction/observations/stub-production/source/bundles/production/entry-production.bundles/entry-production.bundle.md](reproduction/observations/stub-production/source/bundles/production/entry-production.bundles/entry-production.bundle.md) | Actual emitted bundle |
| [reproduction/observations/stub-production/source/child.md](reproduction/observations/stub-production/source/child.md) | Public synthetic source |
| [reproduction/observations/stub-production/source/entry.md](reproduction/observations/stub-production/source/entry.md) | Public synthetic source |
| [reproduction/observations/stub-production/source/profiles/fixture.md](reproduction/observations/stub-production/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/stub-production/source/profiles/production.md](reproduction/observations/stub-production/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/stub-production/stderr](reproduction/observations/stub-production/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/stub-production/stdout](reproduction/observations/stub-production/stdout) | Actual compiler standard output |
| [reproduction/observations/writer-selected-over-default/process.stderr](reproduction/observations/writer-selected-over-default/process.stderr) | Captured process diagnostic stream |
| [reproduction/observations/writer-selected-over-default/result.json](reproduction/observations/writer-selected-over-default/result.json) | Evidence checks, hashes or expectations |
| [reproduction/observations/writer-selected-over-default/source/bundles/fixture/entry-production.bundles/entry-production.bundle.md](reproduction/observations/writer-selected-over-default/source/bundles/fixture/entry-production.bundles/entry-production.bundle.md) | Actual emitted bundle |
| [reproduction/observations/writer-selected-over-default/source/child.md](reproduction/observations/writer-selected-over-default/source/child.md) | Public synthetic source |
| [reproduction/observations/writer-selected-over-default/source/entry.md](reproduction/observations/writer-selected-over-default/source/entry.md) | Public synthetic source |
| [reproduction/observations/writer-selected-over-default/source/profiles/fixture.md](reproduction/observations/writer-selected-over-default/source/profiles/fixture.md) | Public synthetic source |
| [reproduction/observations/writer-selected-over-default/source/profiles/production.md](reproduction/observations/writer-selected-over-default/source/profiles/production.md) | Public synthetic source |
| [reproduction/observations/writer-selected-over-default/stderr](reproduction/observations/writer-selected-over-default/stderr) | Actual compiler diagnostic stream |
| [reproduction/observations/writer-selected-over-default/stdout](reproduction/observations/writer-selected-over-default/stdout) | Actual compiler standard output |
| [reproduction/results.json](reproduction/results.json) | Evidence checks, hashes or expectations |
| [reproduction/shape-expectations.json](reproduction/shape-expectations.json) | Evidence checks, hashes or expectations |
| [results.json](results.json) | Actual command statuses, diagnostics and source/bundle hashes |
| [shape-expectations.json](shape-expectations.json) | Authored shape validity and actual baseline statuses |
| [todos.md](todos.md) | Sequential delivery steps |
| [validate.py](validate.py) | Retained evidence method |
| [validation.json](validation.json) | Evidence checks, hashes or expectations |
| [w00.md](w00.md) | Declared files and required checks |

## Links

| Resource | Link |
| --- | --- |
| Epic | https://github.com/m2ux/prosiform/issues/894 |
| Initiative | https://github.com/m2ux/prosiform/issues/867 |
