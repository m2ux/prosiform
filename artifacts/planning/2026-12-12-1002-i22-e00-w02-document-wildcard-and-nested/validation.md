# W02 Validation

The tested task head is [2de0e06ac](https://github.com/m2ux/prosiform/commit/2de0e06acee2b847f94097f9a999fc05dce6a749), based on the W01 merge [c5ffb9b6e](https://github.com/m2ux/prosiform/commit/c5ffb9b6e61e993ff97c684b6fc821e96d054acd).

## Paired Example

AC3 is observed by the [executable example](https://github.com/m2ux/prosiform/tree/2de0e06acee2b847f94097f9a999fc05dce6a749/example/preset-imports) and its [integration tests](https://github.com/m2ux/prosiform/blob/2de0e06acee2b847f94097f9a999fc05dce6a749/src/tests/test_example_preset_imports.py). All four documented commands ran in a copy of the example. The entry and worker Markdown bundles match their inline controls byte for byte, the default-only listing prints an empty object, and verification passes before the source is edited.

The ledger records both YAML files as metadata, with matching hashes. Its substitution origin is the strict declaration in policy.yaml, reached through the worker's default and the review-policy preset in settings.yaml. Changing policy.yaml makes verification report that source. The focused example, import and budget checks passed all 92 tests.

## Documentation Checks

AC4 is observed by the [shared settings guide](https://github.com/m2ux/prosiform/blob/2de0e06acee2b847f94097f9a999fc05dce6a749/docs/writing/presets.md#shared-settings) and the [preset import contract](https://github.com/m2ux/prosiform/blob/2de0e06acee2b847f94097f9a999fc05dce6a749/docs/design.md#preset-imports). The three-node Mermaid diagram rendered and matches the executed source chain. The guide keeps the page's section order and states remedies in the refusal table.

The prose, reachability and invocation checks passed. All links in the five edited documentation pages resolved. The conformance report, independence check, Ruff, targeted mypy and git diff check also passed.

## Plan Change

Folded work under AC4 adds docs/internals/architecture.md to remove the hard-coded budget count found during the documentation review.

## Repository Checks

The committed task head passed make check, including 2,398 build tests, 1,689 check-harness tests and 1,004 fixtures. The [same head's GitHub Checks run](https://github.com/m2ux/prosiform/actions/runs/48964879003) records the remote result.
