# W03 Validation

Tested head: `0000e6cb1` on `i20/e03/w03-public-ledger-contract-and`, pf 0.38.0, the design read at engineering revision `cce5c1dfd`.

## Example Check

AC6. `src/tests/test_example_build_ledger.py` runs the `pf` the build installs as a process over a copy of `example/build-ledger/`, with the command lines its README gives:

| Test | Holds |
| --- | --- |
| `test_the_command_the_build_installs_is_present` | The console script beside the test interpreter, so no case passes without the command line |
| `test_a_run_publishes_its_bundles_with_its_ledger_and_digest` | `pf --ledger -o out entry.md` publishes `entry.bundles/` with both bundles, `ledger.yaml` and the checksum line for the ledger's bytes |
| `test_each_ledger_matches_the_published_schema` | The default and `trial` runs' ledgers validate against `fixtures/ledger.schema.json` |
| `test_the_ledger_states_the_facts_the_readme_states` | The level map and its origin; the three sources, each hash equal to the file's bytes and each `content`; each bundle's hash equal to the published file; roles, documents, the worker's level and model; content sources; the `briefs` row and the `dispatches` row |
| `test_the_ledger_records_the_model_the_build_published` | The `trial` run's ledger names `haiku` on the level map, the dispatch and the worker; its sources hash the same and its worker bundle is the same bytes |
| `test_the_bundles_are_the_same_bytes_without_the_ledger` | One command line with and without `--ledger` returns the same status, standard output and diagnostic codes, writes the same bundles, and adds only the ledger and its digest |
| `test_a_check_run_writes_the_published_ledger_and_nothing_else` | `pf -c --ledger` writes the published ledger's bytes to standard output and nothing to the output folder |

Result: passed, 8 cases.

## Documentation Checks

AC6. At the tested head:

- `make links`: every reference in 467 documents resolved, the example's README and the new Bundles section among them.
- `make vocabulary`: 49 contract terms marked in the design at `cce5c1dfd`, each defined in `docs/glossary.md`, every definition carried by the contract, and no avoided term on a page under `docs/`.
- `make tables`: the architecture's module table and the checks' command tables each name what the project declares.
- `make invocation`: the options table, `--ledger` among them, agrees with the build's help output.

Result: passed.

## Full Checks

`make check` at the tested head, with `PROSIFORM_BUILD="uv run --project <unit checkout>/src --frozen pf"`, outside `sbx`: every target passed, `test` with 2245 tests, `harness` with 1508, `corpus` with 920 fixtures, and `links` with every reference in 467 documents resolved.

## Review

The delivering session reviewed the example against the work item's Review row: its sources are synthetic review instructions naming no application, project, journal or private source; its model names are the public examples `docs/dispatch.md` uses. Every page states the ledger as build facts, keeps the agent's runtime, delivery, warnings and policy outside it, and links the option's pages rather than restating them. The work item asks for no cross-family review.

## Folded Work

`ledger-matrix.md` named its tasks `E02:W02` and `E02:W04` and gave the hand-written 0.36.0 specimen as two fixtures' expected ledger. It now names the delivered I20:E03 tasks, states the corpus fixtures' ledgers as the build's, marks the specimen ledgers as the frozen 0.36.0 record pointing at the Admitted Form, and names the example's test.

## Change List

| Change | Kind | State |
| --- | --- | --- |
| Row W03: `engineering:…/ledger-matrix.md` added to the declared files, brought in line with the delivered E03 task ids and the admitted form | Folded work | Applied |
