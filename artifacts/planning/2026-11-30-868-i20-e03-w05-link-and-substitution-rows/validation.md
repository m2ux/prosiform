# W05 Validation

Tested head: `0c0f73135` on `i20/e03/w05-link-and-substitution-rows`, pf 0.38.0. Each build runs `cli.main` in process over a tree in `src/tests/test_ledger.py`, observing every bundle it builds, and projects the observed records. The run tree's projected rows equal the hand-written W00 run specimen's `substitutions`, `dispatches` and `deferrals`, and its bundle hashes equal the W00 frozen control's.

## Dispatch Rows

`test_links_from_two_sources_to_one_bundle_are_two_rows`: an entry selecting a grouped document's section by fragment, the entry and that section each dispatching one target whose `default` names a brief and a level. The entry bundle holds two `dispatches` rows naming one published bundle, sources `entry.md` and `guide.md`, each with its own title, level and model; a `briefs` row for each dispatch, and each brief region a content row whose lines are the brief's.

Result: passed.

## Briefs And Deferrals

`test_brief_and_deferral_rows_are_held_to_their_sources`:

- Each brief row names its dispatch's target, and its section is the brief the target's `default` declares and a heading the target carries.
- A `¬` link the entry writes, a `¬↳` deferred directive the entry writes and a titled `¬` link a carried document writes are three `deferrals` rows, each naming its writing source and target; each `published` value stands verbatim in the published bundle.
- The run tree's deferral carries `["recorded"]`, published as the bundle writes it, and its picking dispatch names each alternative's bundle under `choices`.

Result: passed.

## Substitutions And Scope

`test_each_bundle_records_the_substitutions_it_used_with_their_scope`, through `ledger.substitutions`:

- An entry's run-scoped pair the entry bundle and its dispatched bundle both use is a row of each bundle, declared and effective scope `run`.
- The entry's `default` pair is a row of the entry bundle alone, declared and effective scope `document`.
- The run tree's trial stub is a `stand-in` row of scope `run`; each worker bundle records its own `routing` rows, `alpha` or `beta` beside `small`.
- The serialized rows carry `key`, `substitute`, `kind`, `declared` and `preset` only.

Result: passed.

## Negative Controls

`test_a_pair_two_references_use_is_one_row_and_an_unheld_pair_is_refused`: two references to one key in one bundle are one row, a bundle that never uses the pair records none, and a served substitution whose pair is not in force raises `Undeclared` naming the bundle and the pair.

Result: passed.

## Schema, Determinism And Notation

- `test_each_ledger_reads_back_and_validates_against_the_schema`: each of six trees' ledgers reads back as its data, validates against `fixtures/ledger.schema.json` under Draft 2020-12, and keeps the schema's key order with every string double-quoted.
- `test_one_build_writes_the_same_ledger_bytes_twice`: for each of the six trees, one command line run twice writes identical bytes, and reordered captures write the same bytes.

Result: passed.

## Full Checks

`make check` at the tested head, with `PROSIFORM_BUILD` set to `uv run --project <checkout>/src --frozen pf`: every target passed, `test` with 2217 tests and `harness` with 1487.

## Findings

- **Effective scope equals declared scope in 0.38.0.** A writer's presets put document-scoped pairs in force and the entry's run layers hold run-scoped ones, while an off-entry run declaration stays inactive, so no served pair reaches with a scope other than the one declared. The projection keeps both, as the design asks; W02 decides whether the schema states both or one.
- **A reconstructed `published` value.** A `¬` link's published value is built from its text, rebased destination and gained title, and equals the bundle's bytes for a plain label. A label carrying inline markup, or a diagram deferral, is published in another spelling; W02 reconciles the contract's `published` clause with the form it admits.
- **A brief row per dispatch.** Each dispatch carrying a brief is a row, so two links sharing one lifted brief section give two rows for one carried copy. The contract states one row per carried brief; W02 reconciles it.

## Change List

- No plan change was applied or held. The three findings above stay with W02, whose work item already reconciles the schema and the staged contract.
