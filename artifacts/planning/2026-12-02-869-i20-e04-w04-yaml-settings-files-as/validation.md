# W04 Validation

[PR #931](https://github.com/m2ux/prosiform/pull/931) was checked from a clean checkout at `e3c18e23310c5c33953660098f250f134d06b247`. The checkout includes `65bac1019d001924b13c518ae254a429197bbed7` from `main` and the [YAML target contract](https://github.com/m2ux/prosiform/blob/33882c7398df346ebd60f437beb24adf04fca6c7/artifacts/planning/2026-10-17-prosiform-v1/design.md#preset-imports).

## Import Corpus

`make check` ran all 985 corpus fixtures through the console command from the checked-out build. The import and listing families cover the two new criteria.

| Criterion | Observation |
| --- | --- |
| AC7 | The YAML target's top-level names are looked up by complete normalized name. The selected values produce the same bundle bytes as inline settings, and the preset listing names the settings file and preset. |
| AC8 | A Markdown or `.yml` target, an entry naming `default`, and a settings file declaring `default` each raise `E_INVALID_CONVERSION_METADATA` at the import entry. Each fixture compares exit status and diagnostics and checks the absence of a published bundle. |

The corpus also holds malformed mappings, ambiguous names, impure declarations, cycles, source budgets and lexical paths to the same resolver. The [fixture matrix](../2026-11-26-prosiform-preset-architecture/import-matrix.md) names each case.

## Ledger and Example

The example test builds the shared settings and inline variants through `pf`, compares all bundle bytes, and checks the shared settings file's `metadata` ledger row and the declaration origins. `pf --verify` holds the published set to the ledger and reports the settings file after an edit.

The build tests also hold the resolver to one read per file, the captured YAML bytes' digest and the source recheck before publication.

## Repository Checks

`make check` exited 0 on the task head, with 2,397 build tests, 1,612 check-harness tests and 985 corpus fixtures passing. Ruff, mypy, installed-wheel smoke, layout, tables, link, vocabulary, prose, invocation, conformance, independence and release checks passed. The guide uses the merged documentation structure and the root README's contract revision.
