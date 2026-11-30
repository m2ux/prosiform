# W02 Validation

Tested head: `15dd21313` on `i20/e03/w02-cli-publication-and-check`, pf 0.38.0, the design read at engineering revision `cce5c1dfd`. Publication tests run `cli.main` in process over copies of the ledger fixtures' source trees; corpus fixtures run the build as a subprocess through the corpus runner.

## Unchanged Bundles

AC3. `src/tests/test_ledger_publication.py`:

- `test_a_ledger_leaves_the_bundles_diagnostics_and_status_unchanged`, for each of the four publishing ledger fixtures: one command line with and without `--ledger` returns the same status, standard output and diagnostics, writes the same bundle bytes, and adds only `ledger.yaml` and `ledger.yaml.sha256`; the bundles equal the fixture's expected bundles.
- The corpus fixture `ledger/a-ledger-leaves-the-bundles-unchanged` publishes the fixed-dispatch control in the 0.38.0 mapping form with `--ledger`. Its bundles hash to `609a1788…` and `33d3c874…`, the hashes `baseline.json` froze for the same tree without the option; `a-requested-ledger-names-each-bundle-s-sources` reproduces the W00 run control's `7efad29c…`, `33d3c874…` and `4c0feb2d…`.

Result: passed.

## Publication Boundary

AC4. `src/tests/test_ledger_publication.py`, each against an earlier set standing at the run folder:

| Test | Holds |
| --- | --- |
| `test_the_digest_is_the_checksum_line_of_the_published_ledger` | The digest is the ledger's SHA-256, two spaces, `ledger.yaml` and a line feed |
| `test_a_failing_run_publishes_no_ledger_and_leaves_the_earlier_set` | An unresolved alternative exits 2 and writes nothing |
| `test_a_ledger_the_run_cannot_project_fails_publication_and_publishes_nothing` | A projection refusal exits 3 with `E_PUBLICATION_FAILED` naming the ledger's path; the earlier set stands and no staging folder remains |
| `test_a_ledger_file_refused_once_the_bundles_are_staged_publishes_nothing` | The ledger or the digest write refused after the bundles are staged exits 3; the earlier set stands and no staging folder remains |
| `test_a_folder_the_run_cannot_write_publishes_no_ledger` | A read-only output folder exits 3 and nothing is written |

`ledger/a-failing-run-publishes-no-ledger` and `ledger/a-requested-ledger-is-published-with-its-digest` carry the same boundary in the corpus; the runner holds the digest to the checksum line.

Result: passed.

## Check Mode

AC5:

- `ledger/a-check-run-writes-the-ledger-to-standard-output`: `-c --ledger` writes the ledger to standard output, equal as data to the published run's, and no bundle, ledger or digest.
- `test_a_check_run_writes_the_ledger_it_would_publish_and_nothing_else`: standard output is byte for byte the ledger the same command line without `-c` publishes, and the output folder holds nothing.
- `test_a_check_run_writes_the_ledger_bytes_whatever_the_stream_encoding`: a UTF-16 standard output with CRLF translation still receives the published ledger's UTF-8 bytes.
- `test_a_check_run_whose_standard_output_refuses_the_ledger_fails_publication`: a refusing stream exits 3 with `E_PUBLICATION_FAILED`.

Result: passed.

## Usage

`src/tests/test_cli.py`: `test_a_ledger_beside_no_entry_or_named_twice_is_invalid_usage` refuses `--ledger` given twice, alone, and beside `-v`, `-C`, `-h` and `--presets`, with `E_INVALID_USAGE`; the help response names `--ledger`, and `make invocation` holds it to the options table.

Result: passed.

## Corpus Ledger Evidence

Each expected ledger validates against `fixtures/ledger.schema.json` (`checks/tests/test_corpus.py::test_each_expected_ledger_matches_the_ledger_schema`), and the runner validates each written ledger again before comparing it.

| Evidence for | Fixture | Rows it holds |
| --- | --- | --- |
| AC2 sources | `a-requested-ledger-names-each-bundle-s-sources` | Each opened source with its hash, `content` and `metadata` uses |
| AC2 content and levels | `a-requested-ledger-names-each-bundle-s-sources`, `a-ledger-leaves-the-bundles-unchanged` | Content rows with lines and presets, the level map and its origin, the dispatched bundles' `level` and `model` |
| AC2 grouped fragment | `links-from-two-sources-to-one-bundle-are-two-rows` | A fragment's `lines`, the region's `group` |
| AC2 invocation | `a-requested-ledger-names-each-bundle-s-sources`, `links-from-two-sources-to-one-bundle-are-two-rows`, `a-requested-ledger-is-published-with-its-digest` | A link entry as written, an overridden `depth` budget beside the defaults, `picks: ["beta"]` and the alternative with its choice group |
| AC8 two-source dispatch rows and briefs | `links-from-two-sources-to-one-bundle-are-two-rows` | Two `dispatches` rows naming one bundle, a `briefs` row for each, and each carried brief region |
| AC8 deferrals and picking dispatch | `a-requested-ledger-names-each-bundle-s-sources` | A deferral carrying `recorded`; a picking dispatch's `choices` |
| AC8 per-bundle substitutions | `a-requested-ledger-names-each-bundle-s-sources`, `a-requested-ledger-is-published-with-its-digest` | The `stand-in` on the entry bundle with `scope: "run"`, routing pairs on each worker bundle and the entry with `scope: "document"` |

The runner's own comparison is held by `checks/tests/test_runner.py`: a matching published ledger passes whatever version it names, a differing field is located by its path, a schema departure, a wrong digest, a ledger beside no bundle, a missing ledger or digest, an undeclared ledger and a malformed declaration are each reported.

## Full Checks

`make check` at the tested head, with `PROSIFORM_BUILD="uv run --project <unit checkout>/src --frozen pf"`, outside `sbx`: every target passed, `test` with 2237 tests, `harness` with 1508, `corpus` with 920 fixtures, and `links` with every reference in 463 documents resolved.

## Review

A model of another family than the delivering session (OpenAI Codex, through the local `codex` CLI in a read-only session) reviewed the branch against `i20/e03/main` and the Build ledger section, verdict request-changes. Each finding was reproduced or read against the code:

| Finding | Triage | Resolution |
| --- | --- | --- |
| A deferral label holding a bracket writes an unreadable `published` link | Accepted | The label escapes backslashes and brackets, the title backslashes and quotes; `test_a_deferral_label_with_brackets_publishes_one_link` |
| Check mode wrote the ledger through the stream's encoding | Accepted | `cli.publish_encoded` writes the UTF-8 bytes to the stream's buffer; the encoding test above |
| The runner accepted a ledger written into another folder | Accepted | The ledger and digest must stand in the folder holding the bundles; `test_a_ledger_written_beside_no_bundle_is_reported` |
| Triage filed a ledger fixture's bundle drift as layout | Accepted | Triage files a ledger difference with the streams, which restatement refuses: a ledger records every bundle's hash, so no bundle moves alone |
| A malformed ledger declaration raised in `missing_files` | Accepted | The declaration's type is read first; `test_a_ledger_declaration_that_is_no_table_is_refused` |

The reviewer did not exercise the filesystem refusals on disk; the publication tests above do.

## Findings Reconciled

| Finding | Resolution |
| --- | --- |
| 1. Scope field | One field, `scope`, required by the schema. A pair serves only at the scope its presets declare, so declared and effective scope never differ in 0.38.0; `ledger.Substituted` holds one `scope`, the layer it served at. |
| 2. W00 frozen controls in the 0.36.0 list | The specimens stay as the frozen 0.36.0 record that `baseline.json` and other epics cite. The corpus fixtures hold the run and fixed-dispatch trees in the 0.38.0 mapping form, the stub's pairs under `scope: run`; bundle hashes equal the frozen ones, and the ledgers are the build's. |
| 3. Title-heading line counts | The contract follows the build: an absorbed title is generated structure, so `alpha.md` spans `[6, 6]`. The design's `content` row states it. |
| 4. Deferral `published` | One Markdown form: the label's text with backslashes and brackets escaped, the published destination and title, double-quoted and escaped. It equals the bundle's bytes for a plain label; the design and contract state the form. |
| 5. Brief rows | One row for each dispatch naming a brief, beside its dispatch row; each carried copy is a content region. A run with two dispatches from two sections carries two copies, so a row per copy would not be one per brief either. |
| 6. Reachability | `checks/reachability.py` states no reason for `ledger.project` or `ledger.serialize`; `make reachability` reaches both. |
| 7. Choice-group names | The design's **Names** clause states the normalized form, `Harness` written `harness`. |
| 8. Substitution order (found here) | The hand-written clause ordered by declaring document and key; the build orders by first use in the bundle. The design states first use. |

The [ledger contract](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/ledger-contract.md#admitted-form) records each in its Admitted Form section.

## Change List

| Change | Kind | State |
| --- | --- | --- |
| Folded `checks/runner.py`, `checks/triage.py`, `checks/tests/test_runner.py`, `src/prosiform/ledger.py`, `src/prosiform/provenance.py`, `src/tests/test_ledger.py`, `docs/bundles.md`, `docs/glossary.md` and `docs/selection.md` into the unit's files | Declared files | Applied |
| The Build ledger section restored to the design, aligned with the build | Contract reconciliation | Applied |
| Corpus fixtures carry the frozen controls in the 0.38.0 form; specimens kept | Contract reconciliation | Applied |
