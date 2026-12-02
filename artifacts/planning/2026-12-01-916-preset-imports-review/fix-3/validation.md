# Review Fix Validation — Import Target Budgets

> Fix pull request [#926](https://github.com/m2ux/prosiform/pull/926) into `i20/e04/main`, cut from `12cfbedee18764106766014566fb7d750422f2f4`; tested head `c79b03ba7eca9b4ec6e89cec73abe3da5b2a77fe`.

This record covers the fix for finding 2 of the further review of [#916](https://github.com/m2ux/prosiform/pull/916): the diagnostic shape of a budget an import target crosses. The [import contract](../../2026-11-26-prosiform-preset-architecture/import-contract.md#diagnostic-codes) reports `Budget crossed by a target` as for any source, and the design at [`aaf5317`](https://github.com/m2ux/prosiform/blob/aaf5317a5014739da27617ee4e9775f9bcba3a16/artifacts/planning/2026-10-17-prosiform-v1/design.md#preset-imports) counts a target toward `files`, `file-bytes` and `input-bytes` as every source is counted. The design is unchanged.

## Finding

A target crossing a budget was reported as an import refusal. The message read `the import of P from X: ...`, the diagnostic stood at the import entry, it carried no `source`, and its chain ended at the importer. An ordinary source crossing the same budget is reported through `cli.unindexable`.

Reproduced in a copy of `example/preset-imports` at `12cfbed`:

```text
$ pf -c --budget file-bytes=248 entry.md
E_RESOURCE_LIMIT: the import of 'models' from 'settings.md': the run reached 249 raw bytes in one source, which crosses the file-bytes budget of 248
  reference: settings.md
  chain: entry.md
  remedy: restructure the sources, or raise --budget file-bytes
  location: entry.md:5:9

$ pf -c --budget file-bytes=257 entry.md
E_RESOURCE_LIMIT: the source 'worker.md' cannot be safely indexed: the run reached 258 raw bytes in one source, which crosses the file-bytes budget of 257
  reference: worker.md
  source: worker.md
  chain: entry.md → worker.md
  remedy: restructure the sources, or raise --budget file-bytes
```

## Fix

`imports.read`, `imports.read_frontmatter` and `Resolver.target` raise `imports.Crossing`, which carries the crossing, the target's canonical path and the chain reaching it. `cli.importing` reports it through `cli.unindexable`, the source path's own report. The code stays `E_RESOURCE_LIMIT` and the exit status stays 1. The accounting does not depend on the target's file format.

`Frame.route` gives the chain reaching each importing document. It starts from the chain reaching the receiving document and adds each document the import walk passed. A document importing from itself is named once.

The same run at the fixed head:

```text
$ pf -c --budget file-bytes=248 entry.md
E_RESOURCE_LIMIT: the source 'settings.md' cannot be safely indexed: the run reached 249 raw bytes in one source, which crosses the file-bytes budget of 248
  reference: settings.md
  source: settings.md
  chain: entry.md → settings.md
  remedy: restructure the sources, or raise --budget file-bytes
```

`files` and `input-bytes` take the same shape. The listing reads a target's frontmatter within `file-bytes` and reports a crossing the same way, as it reports the listed document's own. No document stated the import-entry shape, so none needed restating. `docs/sources.md` already says a target is counted "as every source is".

The test-only `imports.capture` raises `Crossing` too. Its test asserts the budget and target and is otherwise untouched.

## Fixtures

Each fixture fails at `12cfbed` (triage: `streams`) and passes at the tested head. Each one declares the message text, `reference`, `source` and `chain`.

| Fixture | Budget | Chain |
| --- | --- | --- |
| `fixtures/imports/an-import-target-over-the-file-byte-budget-is-reported-as-a-source` | `file-bytes=200` | `entry.md`, `shared/settings.md` |
| `fixtures/imports/an-import-target-over-the-file-budget-is-reported-as-a-source` | `files=2`, the target reached through another preset of the importing document | `entry.md`, `shared/settings.md`, `shared/base.md` |
| `fixtures/imports/an-import-target-over-the-input-byte-budget-is-reported-as-a-source` | `input-bytes=361`, through a linked importer | `entry.md`, `worker.md`, `shared/settings.md` |
| `fixtures/listing/a-listing-reports-an-import-target-over-the-file-byte-budget-as-a-source` | `--presets`, `file-bytes=100` | `entry.md`, `shared/settings.md` |

## Build Test

A manifest cannot declare a field absent, so the missing import-entry location is held in `src/tests/test_preset_imports.py`:

- `test_a_target_crossing_a_budget_carries_no_location`, once for each of `files`, `file-bytes` and `input-bytes`
- `test_a_listed_target_crossing_file_bytes_carries_no_location`

All four cases fail at `12cfbed` and pass at the tested head.

## Whole-Corpus Sweep

Every corpus fixture ran against both `12cfbed` and the fix, each with and without `--ledger`. The sweep compared exit status, stderr, stdout and every file written. It ran on all 961 fixtures of the fix's corpus, at build source identical to the tested head.

- **Base against fix.** Only the four new fixtures differ, and only in stderr: these are the diagnostics this finding changes on purpose. `publication/an-earlier-set-the-run-cannot-remove-warns` also differs, but only in the random name of the folder it moves aside.
- **With and without `--ledger`.** The differences are the same set at both builds. Each one comes from an invocation that refuses `--ledger` or already carries it: a run with no entry, an informational response, a listing, or a ledger fixture that already passes `--ledger` or `--verify`.

No existing fixture's expected bundles, diagnostics or ledger change, and neither does the example's.

## Cross-Family Review

`codex` reviewed the diff against `12cfbed` read-only, through the codex-peer-review wrapper, after each round of fixes.

| Pass | Finding | Outcome |
| --- | --- | --- |
| 1 | The listing fixture did not hold the message form, and nothing held the absent location for a listing | Accepted: each fixture declares `cannot be safely indexed`; a listing build test checks the absent location |
| 1 | The nested fixture did not cover a same-document hop | Accepted: the `files` fixture reaches its target through another preset of `shared/settings.md` |
| 1 | The capture test module described every refusal as located | Accepted: the docstring names `Crossing` |
| 2 | Build tests repeated message, chain and status checks that the fixtures already hold | Accepted: the build tests assert the absent location alone, under the one-layer rule in `AGENTS.md` |
| 3 | Build tests still asserted `source` | Accepted: removed |
| 4 | Direct `imports.capture` calls start the crossing chain at the target, because the default chain is empty | Rejected: `capture` is the test-only path W06 removes, so the brief leaves it alone. The CLI always passes its own chain. |

The approval came with no blocking issue in any pass.

## Make Check

| Check | Result |
| --- | --- |
| `make check`, with `PROSIFORM_BUILD` naming the fix worktree's build, at the tested head | Pass: 2439 and 1570 tests; 961 corpus fixtures |
| CI at the tested head | [Pass](https://github.com/m2ux/prosiform/actions/runs/46852592922/job/143360858400) |
