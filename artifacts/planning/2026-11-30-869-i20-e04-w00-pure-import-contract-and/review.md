# W00 Review

## Frozen Controls

pf 0.39.0 (`contract/v0.39.0`, `python/v0.39.0` at `a2c8d8482bd5fffc1c94e1a56831341d555ddc42`), installed at `/home/mike1/.local/bin/pf`. [controls/run.sh](controls/run.sh) runs every control and writes [controls/results.txt](controls/results.txt): each command, exit status, standard error and bundle hash. The trees restate the [import specimen set](../2026-11-26-prosiform-preset-architecture/specimens/imports/README.md) in the nested `subst: {pairs}` form 0.39.0 reads, and add a run-scoped entry and a stub receiver.

| Control | Command | Exit | Result |
| --- | --- | --- | --- |
| `inline` | `pf entry.md` | 0 | Standard error empty; `entry.bundle.md` `0a0fe4af…`, `worker.bundle.md` `22be3e89…`, the 0.36.0 specimen bundles byte for byte |
| `proposed` | `pf entry.md` | 1 | `E_INVALID_CONVERSION_METADATA: unknown field prosiform.default.imports` at `entry.md:4:5`; no bundle |
| `run-scope/inline` | `pf '[Run](entry.md "fixture")'` | 0 | Standard error empty; `entry-fixture.bundle.md` `8ef05d2e…`, `worker.bundle.md` `22be3e89…` |
| `run-scope/proposed` | `pf '[Run](entry.md "fixture")'` | 1 | Unknown field `prosiform.fixture.imports` at `entry.md:7:5`; no bundle |
| `stub/inline` | `pf '[Run](entry.md "recorded")'` | 0 | One `W_SUBST_USED`; `entry-recorded.bundle.md` `8ef05d2e…`, `worker.bundle.md` `22be3e89…` |
| `stub/proposed` | `pf '[Run](entry.md "recorded")'` | 1 | Unknown field `prosiform.recorded.imports` at `entry.md:8:5`; no bundle |
| `refusals`, each of `missing-source.md`, `missing-preset.md`, `impure-target.md`, `cycle-a.md`, `imported-conflict.md`, `local-conflict.md` | `pf <file>` | 1 | Unknown field `prosiform.default.imports` at `<file>:4:5`; no bundle |

The proposed metadata is refused today in every role, while each equivalent inline control bundles.

## Validation

| Check | Result |
| --- | --- |
| Each point of the specimen README's "What The Form Needs", "What To Scrutinise" and "Settled At Scrutiny" | Stated in [Preset imports](../2026-10-17-prosiform-v1/design.md#preset-imports) and mapped in [import-contract.md](../2026-11-26-prosiform-preset-architecture/import-contract.md) |
| Each refusal in `refusals/diagnostics.txt` | Its code and exit status in the contract's Diagnostic Codes; each difference listed under Departures From The Specimen Set |
| The plan's import decisions in `decisions.md` and `design.md` "Pure Imports", and the scoped-substitution "Later Integrations" | Stated; the receiver owns `subst.scope`, and a target stating `scope` is impure |
| The matrix against `specimen-matrix.md`'s Imports line | Every case carried by a fixture W02 declares or a test module W01, W02 or W03 declares: 7 fixtures, 60 cases |
| Diagnostic codes | One new code, `E_IMPORT_CYCLE`; every other import refusal reports an existing code |
| Bundler source | Unchanged; no agent called beyond the review below |

## Cross-Family Review

Codex CLI 0.172.0, `codex exec -s read-only`, over the design diff, the contract, the matrix, the specimen set, the plan's decisions and the frozen controls. Verdict: REJECT, on F1, with no import-carried body, role, implicit default or name-based inheritance found, and the controls confirmed. Every finding is fixed in this delivery.

| Finding | Severity | Disposition |
| --- | --- | --- |
| F1. A deferral resolving no import cannot validate a `?group` request whose relevance an imported pair decides | High | Fixed: a plain deferral resolves none; a deferral carrying `?` or `?group` resolves the imports request validation reads, as metadata, with every refusal; matrix rows added |
| F2. "Off-entry activation of a receiving preset is refused" caught document-scoped receivers | Medium | Fixed: the refusal names run-scoped receivers (`E_INVALID_USAGE`, 2) and stubs (`E_STUB_OFF_ENTRY`, 1); a document-scoped receiver is selected anywhere |
| F3. A name matching `strict` and `Strict` had no outcome | Medium | Fixed: `E_INVALID_CONVERSION_METADATA` at the entry, each declaration `related`; ordinary tag selection unchanged |
| F4. The importer-only unused rule misclassified a run pair a non-importing child uses | Medium | Fixed: importer accounting for document scope; actual use across the set for run scope and stubs |
| F5. Every target was given `use: "metadata"` | Medium | Fixed: imports contribute no bytes; a target a bundle also carries has `use: "content"`; dual-use row added |
| F6. The matrix ordered equal origins local-first against the ledger's path order | Medium | Fixed: path order holds, recorded as a specimen departure; `imports` lists each importing preset once in first-reached order |
| F7. "No effect" for off-entry level conflicts contradicted flattening | Medium | Fixed: flattening still refuses conflicts; valid off-entry levels publish no model |
| F8. The cycle's location departed from the specimen's | Medium | Fixed: the returned-to identity's import is `location` and each later import `related`, matching the specimen and `E_DISPATCH_CYCLE`; exact coordinates in the matrix |
| F9. Missing rows: two-selected and two-reference conflicts, layer precedence, later deferral activation, cached off-entry refusal, byte budgets; the origin fixture could not separate the key and substitute bases | Medium | Fixed: each row added, and a key declared in another folder than its document |

### Second Pass

Codex, `codex exec -s read-only`, over the change from the first pass's contract to `6b6370b0e`, checking F1–F9 and any defect the fixes introduce. Verdict: ACCEPT WITH FINDINGS. F1–F9 each RESOLVED.

| Finding | Severity | Disposition |
| --- | --- | --- |
| N1. A `?group` deferral's target applies every import refusal, yet the contract's Scope And Reach called its imported levels "Unresolved", leaving conflicting levels with two outcomes | Medium | Fixed: those presets are flattened and validated, conflicting levels refusing with `E_INVALID_USAGE`, exit 2, and their levels publish no model in this run; matrix row added |

### Third Pass

Codex, `codex exec -s read-only`, over the N1 fix. Verdict: ACCEPT. N1 RESOLVED; no new finding.

## Plan Changes

| Change | State |
| --- | --- |
| Epic #869 row W00 links its final delivering commit, the one recording the third review pass | Applied |
| AC1 tick and the W00 Done cell | Held for the coordinator's criterion verification |

No issue arose from this delivery.
