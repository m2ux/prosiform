# W01 Checkpoint Replan

The work item's sixty-minute checkpoint, taken at `main` 0b3747946 (pf 0.38.0). The ledger's facts sit in five modules the work item does not declare, so W01 stops before implementation and proposes a smaller, layered plan.

## What A Real Build Retains

Probed by running `cli.bundle_one` and `cli.dispatched_set` in process over the [run specimen](../2026-11-26-prosiform-preset-architecture/specimens/ledger/run/), rewritten in the 0.38.0 `subst` form.

| Ledger field | Retained today | Where the fact is lost |
| --- | --- | --- |
| `build`, `invocation` | Yes: version, profile, entry text, picks, budgets | — |
| `sources.path`, `.sha256` | Yes: `Bundled.captured`, raw-byte digests | — |
| `sources.use` | No | Needs the paths each bundle carries; `compose` keeps its final groups to itself (`cli.py`) |
| `bundles.file`, `.role`, `.document`, `.selected` | Yes: `Bundled.name`, `.selection` | — |
| `bundles.sha256` | Yes: from `Bundled.text` | — |
| `content` rows: `source`, `lines`, `presets`, `group` | No | `compose` returns the bundle text alone; the `provenance.Record` ranges, their tags and group depth stay inside it (`cli.py`) |
| `content.choices` | Partly: `Bundled.choices` holds each document's resolution | Region-level attribution needs the content rows |
| `levels` origin (`declared`, `preset`) | No: `Bundled.models` holds name and model | `closure.level_map` drops the declaring preset |
| `stubs` | Yes: the entry conversion | — |
| `substitutions` per bundle | No | `closure.Redirects` is one run-wide record, deduplicated across bundles, so a pair two bundles use is recorded once |
| `dispatches` per link | No | `compose` and `bundle_one` deduplicate hops by target and by selection; titles, levels and bundle files per link live in `dispatch.Placing` |
| `briefs` | No | `composition.Composing.brief` records headings, not the brief's target and section |
| `deferrals` | No | The published deferral link is built in `cli.py` and not retained |

## Further Findings

- **The frozen controls no longer build.** Both W00 trees use the 0.36.0 `subst` list; pf 0.38.0 refuses them with `E_INVALID_CONVERSION_METADATA: prosiform.recorded.subst must be a mapping`. W02 owns reconciling them, so W01's tests need trees of their own in the 0.38.0 form.
- **Scope has no schema field.** The work item asks for declaration scope recorded apart from the run mapping. The W00 schema states no scope field, and W02 owns reconciling the schema, so a W01 ledger can carry scope in its projection but cannot serialize it and stay schema-valid.

## Proposed Plan

Grow in layers. Each task ends with a ledger that serializes and validates; none wires the command line, so no partial ledger reaches a user before W02.

| Task | Description | Component | Coverage | Depends on |
| --- | --- | --- | --- | --- |
| W01 | Ledger serializer and the bundle core: `build`, `invocation`, `levels`, `stubs`, `sources`, `bundles` and their `content` rows | main:src/prosiform/ledger.py, main:src/prosiform/cli.py, main:src/prosiform/closure.py, main:src/tests/test_ledger.py | AC2 | W00, E02:W03 |
| W05 | Link and substitution rows: one `dispatches` row per written link, `briefs`, `deferrals` and per-bundle `substitutions` with scope | main:src/prosiform/ledger.py, main:src/prosiform/dispatch.py, main:src/prosiform/provenance.py, main:src/prosiform/closure.py, main:src/prosiform/composition.py, main:src/prosiform/cli.py, main:src/tests/test_ledger.py | AC2 | W01 |

W02 then depends on W05 instead of W01. Two-source dispatch rows, the duplicate-reference control and the scope facts move to W05; serialization, ordering, determinism, schema conformance and the missing-reference control stay with W01.

## Decisions

User decisions, 2026-11-30:

- **The split.** The two tasks above.
- **Scope serialization.** W05 retains declared and effective scope in its projection rows, and W02 admits the schema field when it reconciles the schema.

## Change List

- Applied — task creation, epic #868 row W05: add "Link and substitution rows" covering AC2, depending on W01 ([w05.md](../2026-11-26-prosiform-preset-architecture/scoped-substitution/e03/w05.md)).
- Applied — folded work, epic #868 row W01: narrow W01 to "Ledger serializer and bundle core" and widen its Component to `cli.py` and `closure.py` ([w01.md](w01.md)).
- Applied — folded work, epic #868 row W02: depend on W05 in place of W01.
- Applied — folded work, epic #868 AC2: narrowed to sources, content selections, levels and invocation facts (W01); new AC8 carries dispatch rows, briefs, deferrals and scoped substitutions (W05).
- Applied — folded work, epic #868 row W01: the delivery ships the W00 schema as `fixtures/ledger.schema.json` for its schema test, states the projection's reachability reason in `checks/reachability.py` and lists `ledger` in `docs/architecture.md` ([w01.md](w01.md)).
- Applied — folded work, epic #868 row W02: wiring the option removes the projection's reachability reason ([w02.md](../2026-11-26-prosiform-preset-architecture/scoped-substitution/e03/w02.md)).
