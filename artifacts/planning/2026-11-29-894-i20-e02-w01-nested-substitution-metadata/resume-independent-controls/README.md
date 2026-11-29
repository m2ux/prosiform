# Independent Resumed Controls

Profile-validity semantics remain pending. This continuation supplies canonical metadata controls, fixed alternative cardinality before map conflict, and source preservation. It admits no discovery traversal or governing contract and completes no acceptance criterion.

## Observed Checks

- 649 focused build tests pass: test_cli.py 335, test_subst.py 82, test_metadata.py 200, test_entry_presets.py 32. [Counts](focused-checks.json), [actual run](pf-e02-resume-focused-1.log), [collection](pf-e02-resume-collected.log).
- 33 source/invocation fixtures pass. [Corpus run](source-controls.log) and [every actual diagnostic](actual-fixture-diagnostics.json) identify each case, exit status and emitted diagnostic fields. Diagnostic counts: E_INVALID_CONVERSION_METADATA 23, E_INVALID_FRONTMATTER 2, none 5, E_ALTERNATIVE_UNRESOLVED 2, E_INVALID_USAGE 1.
- Configured owner lint passes for cli.py, metadata.py, closure.py and test_metadata.py. [Actual lint](pf-e02-resume-owner-lint.log).
- All 21 frozen historical source/result files match their recorded hashes. The active specimen README index has a preexisting W00 update and matches the resume-start revision. All held candidate files retain their hashes except the intended cli.py and test_metadata.py edits. [Exact preservation result](source-preservation.json).

## Ordering Controls

| Fixture ID under run-substitution-refusals | Actual exit | Actual diagnostic |
| --- | --- | --- |
| conflicting-profiles | 2 | E_ALTERNATIVE_UNRESOLVED, several alternatives selected in profile |
| equal-pairs-with-conflicting-profile-choices | 2 | E_ALTERNATIVE_UNRESOLVED, several alternatives selected in profile |
| same-layer-conflict-without-alternatives | 2 | E_INVALID_USAGE, both first/second declarations and their conflicting substitutes |

[Before](before-cardinality-fix.json) preserves the original E_INVALID_USAGE map-conflict report. [After](after-cardinality-fix.json) records the cardinality diagnostic for the same invocation. The existing local_choices owner validates conflicting fixed alternatives before staked combines entry-map contributions. This check decides no unused-profile relevance policy.

## Exact State And Methods

[declared-controls.json](declared-controls.json) names every exact fixture path and criterion-to-check identifier. [source-controls.json](source-controls.json) records compiler module hashes, source/expected hashes and the corpus invocation. [candidate-inventory.json](candidate-inventory.json), [candidate patch](pf-e02-resume-candidate.patch) and [untracked candidate files](candidate-untracked/) preserve the current task worktree.

The first preservation method compared the active W00 README index against its pre-update inventory entry and failed. [That observation](preservation-method-failure.json) remains separate from the corrected source/result and resume-start index checks. The historical hash inventory is untouched.

Methods are [source declaration](pf-e02-resume-controls.py), [ordering fixtures](pf-e02-order-fixtures.py), [initial check](pf-e02-resume-check.py), [preservation audit](pf-e02-resume-preserve.py), and [actual diagnostic capture](pf-e02-resume-diagnostics.py). [The metadata-only run](pf-e02-resume-metadata-1.log) contains 200 passing tests. The original fit-checkpoint observations retain their bytes.

[Report method failures](report-method-failures.json) retain the system-interpreter dependency error and collection-path extraction correction. Both are report-method observations; the completed checks and product are unaffected.

## Remaining Boundary

AC2, AC3, AC4, AC5 and AC9 remain open. Full make check, complete run-map acceptance, task PR/review/merge and contract admission remain unfinished. Existing product branch, worktree and row holds are preserved. No W04/W05 or native run starts. Engineering ownership returns to the coordinator after publication.
