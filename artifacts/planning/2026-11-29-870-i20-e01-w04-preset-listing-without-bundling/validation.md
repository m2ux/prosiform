# W04 Validation

## Source Identity

Final product head [72e8577d168334d07d4a0bce590192218672152f](https://github.com/m2ux/prosiform/commit/72e8577d168334d07d4a0bce590192218672152f), based on 599b3f81a65441f7ec39eda709b536e377c5aabf. The README links the listing contract at immutable engineering commit 3fac11a24c2fdc9c0231f6d0878a0e0452e07522. [validation.json](validation.json) records changed-file hashes and check attribution. No native agent trial ran.

## Listing Corpus

All nine listing fixtures passed before the feature commit. They observe named local groups and choice lines, default/ordinary/stub settings, metadata-only reads despite invalid body syntax and missing body targets, no publication with check/output flags, an empty declaration, a missing declaration, path-only usage, entry-pick and repeated-option refusals, exact 18-byte success, 17-byte overflow, and bounded alignment amplification from a long valid YAML key.

The final fixture correction adds two observed clause labels without changing its source, invocation or expected outcome; the [affected fixture run](final-fixture.log) passed. Each new behavior is observed by a corpus fixture; the source tests own the human presentation.

## Source Checks

- Three human-format tests pass for named and unnamed groups, role ordering, declared setting lines, aligned names and implicit default.
- 647 focused source/metadata/choice tests passed during the shared declaration-reader extraction, including the new renderer tests.
- The complete suite at a2b58f3f0744cbc3b09484a6726125d7f3e57d92 passed 2,192 source tests and 1,395 check-harness tests.
- Compiler and check-source bytes at the final head equal the full-checked head. The bundle-following GUIDE equals the merged base byte for byte. CLI help adds the informational option.

## Full Required Checks

[make check-all](check-all.log) passed at a2b58f3f0744cbc3b09484a6726125d7f3e57d92: locked dependencies, lint, format, typing, reachability, source and harness tests, 822/822 corpus cases, installed-entry smoke, layout, tables, online links across 463 documents, vocabulary, invocation, conformance, independence and release checks. This target runs the same required set as make check.

Later edits clarify preset-listing stdout and byte-budget prose and attach two observed clause labels to an existing manifest. Source, check code, fixture inputs, invocations and expectations remain identical. [Affected documentation checks](final-docs.log), the [affected fixture](final-fixture.log), and [conformance and independence](final-contract.log) passed after those edits.

Final conformance has 407 clauses, 74 existing uncovered clauses and zero stale fixture declarations. This is compiler and source evidence, not native behavioral acceptance. GitHub exact-head Checks and coordinator source review pass; PR #898 is merged into the epic base.

## Source And Output

- [Public worker source](https://github.com/m2ux/prosiform/blob/72e8577d168334d07d4a0bce590192218672152f/example/local-choice-groups/worker.md)
- [Actual public-worker listing](public-worker-listing.txt)
- [All-role listing fixture](https://github.com/m2ux/prosiform/blob/72e8577d168334d07d4a0bce590192218672152f/fixtures/listing/a-listing-names-a-document-s-presets/source/worker.md)
- [Listing renderer](https://github.com/m2ux/prosiform/blob/72e8577d168334d07d4a0bce590192218672152f/src/prosiform/listing.py)
- [Invocation contract](https://github.com/m2ux/prosiform/blob/72e8577d168334d07d4a0bce590192218672152f/invocation.md#preset-listing)

Listing writes no bundles. Existing public example bundles remain governed by their existing corpus observations.

## Retained Corrections

- The first fixture declarations used a scalar message_contains; the existing manifest schema requires an array. The declarations were corrected before acceptance.
- The first amplification source used a YAML implicit key beyond that syntax's key-length limit. Valid explicit-key YAML now reaches the intended output-budget boundary.
- A repeated population helper duplicated documentation rows and a section; the duplicates were removed before the complete suite.
- The sandbox's UV cache was read-only. Focused checks used this task's installed venv binaries; the required complete check used the locked task environment with host permissions.
- The first contract lookup lacked the engineering commit in the product object store. Fetching the published immutable contract supplied it before conformance ran.
