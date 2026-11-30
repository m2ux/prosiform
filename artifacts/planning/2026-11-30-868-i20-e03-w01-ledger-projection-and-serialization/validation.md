# W01 Validation

Tested head: `95cd2fd45` on `i20/e03/w01-ledger-projection-and-serialization`, pf 0.38.0. Each build runs `cli.main` in process over a tree in the 0.38.0 `subst` mapping form, observing every bundle it builds, and projects the observed records.

## Projection

| Test | Holds |
| --- | --- |
| `test_a_run_projects_each_source_and_bundle_from_its_records` | The run tree (stub, picking dispatch, deferral): invocation, budgets, level origin, stub, each source's hash equal to the file on disk and its `use`, each bundle's hash equal to the published file and to the W00 frozen run control's hash, role, document, selected, level, model and content rows |
| `test_each_content_span_names_lines_its_bundle_carries` | For three builds, the first and last line of every content row are lines the published bundle carries |
| `test_a_grouped_fragment_records_its_span_group_budget_and_level_origins` | A fragment's span, the `group` of each grouped region, an overridden budget beside the defaults, a selected preset holding a level over `default`, and a second selected preset under `also` |
| `test_a_picked_entry_records_its_pick_and_the_alternative_in_force` | `--pick beta` in `picks`, and `beta` with its normalized choice group in `content.choices` |

Result: passed.

## Schema

`test_each_ledger_reads_back_and_validates_against_the_schema`: each of the three ledgers reads back as the data it was written from and validates against `fixtures/ledger.schema.json`, the W00 schema, under Draft 2020-12.

Result: passed.

## Determinism

`test_one_build_writes_the_same_ledger_bytes_twice`: one command line run twice over one tree writes identical ledger bytes, and the projection writes the same bytes from the captures in reversed order.

Result: passed.

## Notation

`test_keys_follow_the_schema_and_every_string_is_double_quoted`: every mapping's keys stand in the schema's order, every string is double-quoted, a list of scalars is written on one line, and a preset named `off` reads back as a string.

Result: passed.

## Negative Controls

`test_a_carried_source_the_run_never_captured_is_refused`: a carried source missing from the captures refuses the projection with `Unrecorded`, naming the source and the bundle. `test_a_reference_percent_encodes_what_its_grammar_splits_on`: `%` and `#` in a reference's path are percent-encoded.

Result: passed.

## Full Checks

`make check` at the tested head, with `PROSIFORM_BUILD` naming this checkout's build: every target passed, `test` with 2205 tests and `harness` with 1487.

## Findings

- **An absorbed title is not a carried line.** A document whose first heading becomes its file heading carries that heading as generated structure, so its content row starts at the body: `alpha.md` records `[6, 6]` where the hand-written W00 specimen states `[4, 6]`. The contract lists file headings as bundle bytes, so W02 reconciles the specimen.
- **The projection is reached by tests alone until W02 wires the option.** `checks/reachability.py` states that reason for `ledger.project` and `ledger.serialize`; W02 removes it.
