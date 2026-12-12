## Overview

An author can keep every supported preset field in a YAML file and compose shared presets through explicit and wildcard selectors. A build produces the effective preset when its contributions agree and identifies the declarations to repair when they conflict. An author can inspect how one preset resolves before bundling.

## Problem

- **Shared files cover only part of a preset.**
  Roles and explicit substitution scope must be written in Markdown even when an author reuses them across documents.
- **Reusable settings need complete names at each import.**
  Adding another matching preset means editing the selector list. A nested YAML file is supported, and the public example stops after the first file.
- **Broader composition creates new conflicts.**
  Existing flattening checks levels and substitution pairs. YAML-hosted roles can also disagree or produce an invalid combination in the receiving document.

## Proposal

- **Compose named YAML presets.**
  Grouped `imports` selects exact names or wildcard matches inside the named file. The same resolver brings all supported preset fields through nested YAML files and retains each declaration's origin.
- **Resolve the receiving preset before use.**
  Compose applicable YAML and Markdown fields, coalesce equal contributions and check the effective roles and scope before bundling uses them. Keep each source's existing path semantics.
- **Use specific diagnostics.**
  A failed selection, malformed declaration, cycle or incompatible combination gets its own applicable diagnostic. An incompatible combination identifies the contributing declarations and prevents publication.
- **Explain one effective preset.**
  An opt-in command reports concrete matches, composed values and declaration origins for one local preset named by its exact authored key. Preset discovery keeps its existing response shape.
- **Document and verify the contract.**
  Authoring pages and a runnable nested example show valid uses and failure remedies. Corpus and focused compiler checks cover the build, listing and ledger.

## Work Breakdown

| Epic | Description | Coverage | Depends on | Done |
| --- | --- | --- | --- | --- |
| [E00](https://github.com/m2ux/prosiform/issues/1002) | Import Selectors | AC1, AC3, AC4, AC5 | | |
| [E01](https://github.com/m2ux/prosiform/issues/1003) | Effective Presets | AC1, AC2, AC3, AC4, AC5 | | |
| [E02](https://github.com/m2ux/prosiform/issues/1004) | Preset Explanation | AC4, AC5, AC6 | | |

## Acceptance Criteria

- [ ] **AC1.** A build from nested YAML presets selected by exact, full or partial names produces the same effective configuration as the equivalent inline presets, as the import corpus and paired example show.
- [ ] **AC2.** Every supported preset field is expressible in YAML with the same receiving-document behavior as the inline form, as the field-equivalence and listing cases show.
- [ ] **AC3.** A build with unresolved or incompatible composition preserves existing publication and reports an applicable code with the relevant source locations, as the negative import and publication fixtures show.
- [ ] **AC4.** The published authoring and diagnostic guidance describes behavior exercised by the corpus and the executable examples, as `make check` shows.
- [ ] **AC5.** The public documentation retains Prosiform's page layout, concise prose and diagram conventions, as `make prose` and the documentation review show.
- [ ] **AC6.** An author can inspect one resolved preset's selector matches, effective values and declaration origins without publishing a bundle, as the explanation corpus shows.

## Non-Goals

- Filesystem wildcard paths, remote settings or automatic preset inheritance between unrelated documents.

## References

- **R1.** **Source.** [Initiative scope and conflict matrix](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-12-i22-yaml-preset-composition/scope.md) — the authoring contract and diagnostic boundary.
- **R2.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-12-i22-yaml-preset-composition) — the work items, dependencies and checks.
- **R3.** [Feasibility investigation](https://github.com/m2ux/prosiform/blob/ae53decaf2ed12c3b472e518cd564d9b787ab87c/artifacts/planning/2026-12-12-yaml-preset-composition/README.md) — source and CLI evidence for the 0.46.0 baseline.
- **R4.** [Grouped imports](https://github.com/m2ux/prosiform/issues/997) — the grouped selector grammar shipped in 0.46.0.
- **R5.** **Source.** [Prosiform documentation style](https://github.com/m2ux/prosiform/blob/9daaccdabb99b7c8d488d5a1657b08efdf517625/AGENTS.md#documentation) — the existing page sequence, prose limits, figure rules and single owner for each rule.
