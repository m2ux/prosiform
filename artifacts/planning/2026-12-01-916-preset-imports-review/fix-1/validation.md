# Review Fix Validation

> Fix pull request [#921](https://github.com/m2ux/prosiform/pull/921) into `i20/e04/main`, cut from `c1d778b766ff0172680f211d72123fb2a1aa0ad2`; tested head `1ae537b6c85f1fb71a6ebb692de657e3bb4d0d29`.

This record covers the fixes for the three nonblocking findings in the integration review of [#916](https://github.com/m2ux/prosiform/pull/916). It lists the fixtures that hold each fix and the results. Each fix brings the build in line with the design at [`aaf5317`](https://github.com/m2ux/prosiform/blob/aaf5317a5014739da27617ee4e9775f9bcba3a16/artifacts/planning/2026-10-17-prosiform-v1/design.md#preset-imports) and the [import contract](../../2026-11-26-prosiform-preset-architecture/import-contract.md). The design is unchanged.

## Finding 1

An imported preset warned with `W_PRESET_UNUSED` in one layout. The importing preset sat in one bundle, and only a different bundle carried the target's document as content. Each bundle held its own import credit, and the warning's intersection ran only over the bundles that carried the document.

`cli.unused_presets` now gathers import credit from every bundle's read sources across the whole run. `cli.unselected` reports selection alone.

| Fixture | At `c1d778b` | At the tested head |
| --- | --- | --- |
| `fixtures/imports/an-imported-preset-another-bundle-carries-is-not-unused` | Fail: `W_PRESET_UNUSED` for `strict` of `settings.md` | Pass: no diagnostic |

## Finding 2

`pf --presets` read each import target whole and counted it toward `file-bytes` and `input-bytes`. The listed document, by contrast, was read by its frontmatter alone.

`imports.Resolver` now takes a `reader`. A bundling traversal keeps `imports.read`, which reads and counts the whole target. The listing passes `imports.read_frontmatter`, which reads the head through `access.read_head` within `file-bytes` and counts nothing toward `input-bytes`. Both readers share `imports.declared` to decode the frontmatter.

| Fixture | At `c1d778b` | At the tested head |
| --- | --- | --- |
| `fixtures/listing/a-listing-reads-import-targets-by-frontmatter` (`file-bytes=200`, `input-bytes=1`, target 502 bytes) | Fail: `E_RESOURCE_LIMIT`, exit 1 | Pass: listing with the import's origin |

## Finding 3

A refused imported `subst` pair named the bundle's entry as its `reference` and `chain`. The importing document was missing from the chain.

The resolver now hands the pair check the target that the import entry names. `cli.imported_pairs` raises each refusal as an import refusal, with that target as its reference, and `cli.importing` adds the chain that reaches the importing document. The cross-family review found the same gap in a refusal raised while decoding the target's frontmatter. `imports.declared` now names the import's target in that refusal too.

| Fixture | At `c1d778b` | At the tested head |
| --- | --- | --- |
| `fixtures/imports/an-imported-pair-refusal-follows-its-importer-s-chain` (non-Markdown substitute) | Fail: reference `guide.md`, chain `guide.md` | Pass |
| `fixtures/imports/an-imported-key-mapped-twice-follows-its-importer-s-chain` | Fail: reference `guide.md`, chain `guide.md` | Pass |
| `fixtures/imports/an-imported-pair-naming-no-local-document-follows-its-importer-s-chain` (substitute with a scheme) | Fail: no reference | Pass |
| `fixtures/imports/an-import-target-s-metadata-refusal-names-the-import` (substitute that is no string) | Fail: no reference | Pass |

All three findings are held by fixtures, not build tests. `AGENTS.md` assigns any case that a source tree and an invocation can state to the corpus.

`test_each_target_document_is_read_once_per_bundle` now counts calls to `read_source` inside `imports`, not calls to `imports.read`. The resolver binds its reader when it is built, so replacing the module's `read` no longer reaches it.

## Fixtures and Example

The PR adds the six fixtures above. No existing fixture's expected bundles, diagnostics or ledger change, and neither do the example's.

## Cross-Family Review

`codex` reviewed the diff against `c1d778b` read-only after each round of fixes. Passes 1 to 4 were accepted and fixed. Pass 5 was rejected as by design. Pass 6 approved the change and raised one finding that predates it, which is held.

| Pass | Finding | Fix |
| --- | --- | --- |
| 1 | The listing fixture's `input-bytes` limit sat above both heads, so it did not show the heads go uncounted | `input-bytes=1` |
| 1 | The new build tests repeated cases the corpus can state | Moved to fixtures, adding the key-mapped-twice case |
| 2 | Nothing held the reference on the substitute-syntax path of an imported pair refusal | Substitute-with-a-scheme fixture |
| 3 | A target's frontmatter refusal from the metadata decoder had no reference | `imports.declared` names the import; non-string substitute fixture |
| 4 | The module docstring and `cli.importing` did not state where each refusal is located or when one exits 2 | Docstrings name each locating owner and the `E_INVALID_USAGE` rule |
| 5 | A conflict between imported declarations names no reference | Rejected: a conflict is located at its first declaration with the other related, as the design states, and involves no single target |
| 6 | A listing that imports one of the listed document's own presets reads that document twice, so a concurrent edit could mix two versions | Held: the duplicate read predates this change and affects a listing only, which publishes nothing; approved otherwise |

## Whole-Corpus Sweep

Every corpus fixture whose invocation builds was run with and without `--ledger`. The sweep compared exit status, stderr and every file written beside the ledger:

- 903 fixtures gave identical results.
- 5 differ because they name no entry, so `--ledger` is refused for them, as designed.
- 3 differ only in the scratch folder path that their diagnostics print.

## Make Check

| Check | Result |
| --- | --- |
| `make check`, with `PROSIFORM_BUILD` naming the fix worktree's build, at the tested head | Pass: 2435 and 1564 tests; 956 corpus fixtures |
| CI at the tested head | [Pass](https://github.com/m2ux/prosiform/actions/runs/46586593476/job/142433889514) |
