# W01 Review

## Cross-Family Review

Codex CLI 0.172.0, `codex exec -s read-only`, over `git diff a2c8d8482..HEAD` on `i20/e04/w01-pure-capture-and-direct`, the design's "Preset imports", the import contract and the W01 matrix rows.

### First Pass

Verdict: ACCEPT WITH FINDINGS. Every W01 matrix row tested; no public widening; the moved codes, capture construction and `selector` refactor preserve behaviour.

| Finding | Severity | Disposition |
| --- | --- | --- |
| F1. An encoded folder ending, `settings.md/%2e`, normalized to `settings.md` and was refused `E_TARGET_NOT_FOUND` rather than `E_INVALID_CONVERSION_METADATA` | Low | Fixed: the folder check reads the final segment of the decoded access walk; literal and encoded `.` endings and a trailing `/` against an existing target added |

### Second Pass

Over the rewritten branch at `7bae4bd84`, after F1 and the removal of the unreached import-entry reader. Verdict: ACCEPT. F1 RESOLVED; no dangling reference; moving the entry grammar to W02 judged sound. The later amend to `bf4ba76aa` adds the `imports` row to `docs/architecture.md`'s module inventory alone.

## Own Review

- `checks/reachability.py` refused `metadata._imports`, the import-entry reader, as reached only by tests: the `imports` field is admitted in W02 alone. The reader was removed and its matrix rows moved to W02; see [validation.md](validation.md#matrix-assignment).
- `imports.capture` and its helpers pass reachability because the package names `capture` elsewhere (`Opened.capture`); the product reaches the service once W02 wires it into resolution.
- The `files` budget is counted by the caller that opens the target, W02's resolver; the service holds `file-bytes` and `input-bytes`.

## Plan Changes

| Change | Kind | State |
| --- | --- | --- |
| Matrix row "a malformed list, entry, `path` or `preset`" split: grammar to W02 (`test_preset_imports.py`), path interpretation kept in W01 | Migration | Applied |
| W02 work item's Test row names malformed import lists and entries | Folded work | Applied |
| Epic #869 row W01 links the delivering pull request | — | Applied by Sync Epic |
| AC2 tick and W01 Done | — | Held for the coordinator |
