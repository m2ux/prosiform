## Overview

Preserve source subfolders inside a published bundle set so readers can find the compiled form of a source file by following the same directory layout.

Target: `main`

## Problem

- Prosiform folds the source path into a flat filename. A bundle for `flows/prepare.md` is written as `flows_prepare.bundle.md`. As the bundle set grows, the directory structure becomes harder to see.
- Folding separators into underscores can make distinct sources such as `a/b.md` and `a_b.md` compete for one output file.

## Proposal

- **Mirror source directories inside the bundle set.**
  Keep the source filename, fragment and preset qualifiers in the bundle basename.
- **Resolve references from the file containing them.**
  Emit relative links for dispatches and deferrals and use run-relative paths in the ledger and verification.
- **Check output paths before publication.**
  Reject collisions and keep every file inside the run folder. Update the fixture and evaluation tools to read the directory layout.

## Acceptance Criteria

- [x] **AC1.** Entry and dispatched bundles use nested source directories, including selected fragments and presets, verified by compiler tests and corpus fixtures.
- [x] **AC2.** Relative dispatch and deferral links resolve and the ledger verifies nested paths, verified by compiler, corpus and harness tests.
- [x] **AC3.** Path collisions are refused before publication and a failed write preserves the prior bundle set, verified by a corpus fixture and publication tests.
