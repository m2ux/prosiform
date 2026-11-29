# Held Production Candidate

The joined unit is held at its declared fit checkpoint. The user is deciding whether explicitly selected run configuration is meaningful without selected-link use, or actual-use relevance requires selected-link discovery before capture. No product contract is admitted. No task PR, agent review or product merge is claimed.

## Current Checks

| Criterion | Evidence | Current Result |
| --- | --- | --- |
| AC2 | pf-e02-held-metadata.log | 199 metadata tests pass; canonical malformed-object source controls remain incomplete |
| AC3 | paired-results.json and paired/ | Four document/stub source controls reproduce seven baseline bundle hashes exactly |
| AC3 | pf-e02-held-sources-final.log | Six selected source fixtures pass after restating the bounded candidate's preserved deferred names |
| AC4, AC5, AC9 | candidate-untracked/fixtures/run-substitution-scope and pf-e02-first-result.json | Bounded production entry/child witness passes; complete acceptance matrix remains incomplete |
| AC4, AC5, AC9 | pf-e02-matrix.py | Matrix generation stops on conflicting profiles: capture reports E_INVALID_USAGE before the required alternative-cardinality diagnostic |
| Owner checks | pf-e02-held-owner-lint.log | Configured lint passes for metadata.py, closure.py, cli.py and test_metadata.py |
| Full checks | pf-e02-corpus-current.log and pf-e02-tests.log | Earlier candidate corpus has 811 passes and 12 failures; build tests include conversion failures and 13 environment setup errors; make check has not run |

## Open Implementation Boundaries

- routed currently treats every entry run alternative with pairs as relevant. This is held candidate behavior pending the explicit semantic decision, not an admitted production rule.
- Entry-map preview reports pair conflict before alternative cardinality when two run profiles conflict.
- Parent traversal loads dispatched metadata/briefs before entry picks, but does not discover all transitive child setting uses then. Actual-use relevance requires a bounded feasibility result before production discovery changes.
- Diagnostic/provenance layer accounting, malformed-object controls, fresh/cached selection refusals, full reach/grouping/atomic controls, source docs and governing-contract admission remain unfinished.

## Preserved State

[candidate-inventory.json](candidate-inventory.json) records task HEAD, worktree, every changed/untracked path and its hash. [pf-e02-held-candidate.patch](pf-e02-held-candidate.patch) preserves tracked edits; [candidate-untracked](candidate-untracked/) preserves generated fixture sources and expected bundles. The task worktree retains all candidate edits. No new traversal or global state is added after the hold.

[paired-results.json](paired-results.json) records baseline/current source and compiler hashes with exact bundle hashes. [paired](paired/) holds those emitted bundles. Baseline compiler source is the untouched epic-base worktree at the preparation revision. Both sides of each pair compile from one scratch source/output location.

## Method Failures

The first corpus attempt used relative PYTHONPATH; fixture subprocesses resolved the older installed compiler. pf-e02-corpus.log preserves that method failure and supplies no acceptance claim. The corrected run uses the absolute task-source path and is preserved separately in pf-e02-corpus-current.log.

The initial broad lint command omitted the repository's explicit config, so pf-e02-lint.log includes unrelated inherited lint rules. Configured owner lint is preserved separately. The first full build-test attempt ran under sbx with the host uv cache read-only; 13 linked-bootstrap setup errors report that environment boundary. No unrelated code is changed for either method failure.

## Artifact Inventory

- candidate-inventory.json, pf-e02-held-status.txt, pf-e02-held-candidate.patch and candidate-untracked/: exact held product state.
- paired-results.json and paired/: accepted/current document and stub bundle comparisons.
- pf-e02-held-metadata.log, pf-e02-held-sources.log, pf-e02-held-sources-final.log, pf-e02-held-restate.log and pf-e02-held-owner-lint.log: focused checkpoint runs, including the initial expected-output drift.
- pf-e02-tests.log, pf-e02-focused.log, pf-e02-focused2.log, pf-e02-corpus.log, pf-e02-corpus-current.log and pf-e02-lint.log: original unsuccessful checks retained as observed.
- pf-e02-first-result.json: initial bounded production witness status and diagnostics.
- pf-e02-first-fixture.py, pf-e02-matrix.py, pf-e02-migrate.py and pf-e02-implement.py: exact scratch methods used to create or inspect the held candidate.

The conditional smaller replan remains outside the repository pending the semantic decision. Engineering-only discovery evidence and production helper changes are separate proposed deliverables. W04/W05 and native inference remain outside this unit.
