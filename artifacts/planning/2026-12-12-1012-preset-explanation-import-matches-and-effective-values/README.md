# Preset explanation

[PR #1012](https://github.com/m2ux/prosiform/pull/1012) implements [E02](https://github.com/m2ux/prosiform/issues/1004). The [architecture overview](architecture-overview.md) shows the inspection flow. The [review record](agent-review.json) identifies the reviewed revisions.

## Integration review

The twelve files in the integration diff match the [task inventory](../2026-12-12-1004-i22-e02-w01-explain-one-effective-preset/w01.files.json). The merge tree is identical to the [tested task head](https://github.com/m2ux/prosiform/commit/e45c36d7ddcb10e8cf8e67a8b4288d0eb4077295). [Task validation](../2026-12-12-1004-i22-e02-w01-explain-one-effective-preset/validation.md) covers AC1 through AC3, including the receiving-scope regression and the executable example.

Reviewed option routing, exact selection during decoding, first-visit ordering, capture rechecks and byte accounting. Ordinary listing renders the selection response without collecting selector records. Both overview diagrams rendered successfully.

The GitNexus index matched the integration head. Bulk change detection exhausted its JavaScript heap. The review used the complete Git diff, targeted symbol lookups and the listing flow. The caller check confirmed that execute routes inspection to list_presets, which invokes the shared resolver and selects the response renderer.

The [follow-up review](review-cycle.md) records the UTF-8 stdout fix and verification.
