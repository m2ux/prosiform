## Overview

A workflow that declares a run-entry stub cannot also be included by a wrapper: pf rejects the declaration even when the wrapper does not select it. Permit inert stub declarations in included documents while keeping stub activation restricted to the compilation entry.

Target: `main`

## Problem

- **Reusable entries fail on declaration.**
  Including a workflow with an unselected stub raises E_STUB_OFF_ENTRY before its selection is examined.
- **Activation requires a clear boundary.**
  Allowing declarations must not activate a nested stub merely because its name matches an entry tag.

## Proposal

- **Separate declaration from selection.**
  Permit an included document to declare an inactive stub. Retain E_STUB_OFF_ENTRY when a reference explicitly selects that stub off the compilation entry.
- **Keep run scope at the entry.**
  Only the compilation entry supplies active run-wide stub mappings. Preserve its substitution precedence and dispatch/deferral behavior.

## Acceptance Criteria

- [ ] **AC1.** An included document with an unselected stub compiles, as corpus fixtures demonstrate.
- [ ] **AC2.** Explicit selection of a stub off the compilation entry fails with E_STUB_OFF_ENTRY and publishes nothing, as corpus fixtures demonstrate.
- [ ] **AC3.** An inactive nested stub whose name matches an entry tag supplies no substitution, as corpus fixtures demonstrate.
- [ ] **AC4.** Entry-owned substitutions retain their precedence across inclusion, dispatch and deferral, as regression fixtures demonstrate.
- [ ] **AC5.** The contract, documentation and diagnostic describe the selection boundary, as repository checks confirm.

## References

- **R1.** [Current declaration guard](https://github.com/m2ux/prosiform/blob/cbcfd090ae48b4df6e62edd5913aada151c1cd2a/src/prosiform/cli.py#L2561) — The guard rejects any off-entry stub declaration.
- **R2.** [Current selection rules](https://github.com/m2ux/prosiform/blob/cbcfd090ae48b4df6e62edd5913aada151c1cd2a/docs/selection.md#presets-in-force) — Entry activation, run scope and deferred names.
