# W04 Validation

Tested head: `2e40419f0` on `i20/e03/w04-ledger-verification-of-a`, pf 0.38.0, the design read at engineering revision `8e5b00638`. Build tests run `cli.main` in process over a copy of the ledger fixtures' run tree published with `--ledger`; corpus fixtures run the build as a subprocess through the corpus runner.

## Reported Paths

AC7. `src/tests/test_ledger_verify.py::test_each_change_is_reported_by_the_path_changed`, one case for each change to a published set; each reports one diagnostic whose `source` is the file changed, and exits `1`:

| Case | Code | Reported path |
| --- | --- | --- |
| A changed source | `E_LEDGER_MISMATCH` | `worker.md` |
| A changed bundle | `E_LEDGER_MISMATCH` | `bundles/entry-recorded.bundles/worker-alpha+small.bundle.md` |
| A missing source | `E_LEDGER_MISMATCH` | `beta.md` |
| A missing bundle | `E_LEDGER_MISMATCH` | `bundles/entry-recorded.bundles/worker-beta+small.bundle.md` |
| An unlisted bundle | `E_LEDGER_MISMATCH` | `bundles/entry-recorded.bundles/worker-gamma+small.bundle.md` |
| A set without a ledger | `E_LEDGER_NOT_FOUND` | `bundles/entry-recorded.bundles/ledger.yaml` |
| A ledger this build cannot read | `E_LEDGER_MISMATCH` | `bundles/entry-recorded.bundles/ledger.yaml` |
| A changed ledger | `E_LEDGER_MISMATCH` | `bundles/entry-recorded.bundles/ledger.yaml` |
| A ledger without its digest | `E_LEDGER_MISMATCH` | `bundles/entry-recorded.bundles/ledger.yaml.sha256` |

Further cases in the same module:

- An unchanged set exits `0` with both streams empty, and verification writes nothing.
- Five changes at once are five diagnostics: sources in the ledger's order, bundles in the ledger's order, then the unlisted file.
- The text format names the path and both hashes.
- A ledger refused, reported or unreadable is the one diagnostic even with sources and bundles removed and a bundle added: another schema, a bundle or source named twice, a schema departure, a duplicate key, a collection mapping key, non-UTF-8 bytes, a changed ledger, a missing digest, a digest naming another file.
- The digest is read before the ledger: a missing digest beside an unreadable ledger reports the digest.
- A source reached through a symbolic link exits `1` with `E_SOURCE_SYMLINK`, an absolute source path with `E_SOURCE_OUTSIDE_ROOT`, a path holding NUL with `E_SOURCE_ACCESS`; a bundle that is a symbolic link is `E_LEDGER_MISMATCH`.
- A source above the working directory, recorded `../doc.md` by a build entered with parent segments, verifies, and is reported once changed.
- A name that is no folder is `E_LEDGER_NOT_FOUND`.
- `--verify` twice, or beside an entry, `-o`, `-c`, `--ledger`, `--pick`, `--budget`, `--presets`, `-C`, `-v` or `-h`, exits `2` with `E_INVALID_USAGE`.

Result: passed.

## Reader and Schema

`test_the_reader_and_the_published_schema_decide_the_same_cases`: from the published run's ledger and a copy carrying every optional field the schema states, every one-value change the schema decides (wrong type, empty string, pattern miss, enum and const miss, `1.0` and `4.0` where integers stand, below minimum, missing required key, unstated key, list bounds) is read by the build's `ledger.read` and by `jsonschema`'s Draft 2020-12 validator over `fixtures/ledger.schema.json`; both accept or both refuse, over more than 500 cases. `test_the_reader_reads_the_ledger_under_the_frontmatter_rules` refuses an alias, a duplicate key, a custom tag and a YAML 1.1 directive.

Result: passed.

## Corpus Fixtures

The nine verification fixtures under `fixtures/ledger/`, each the first fixture's run tree with its published set and one change, run through the corpus runner: `an-unchanged-set-verifies`, `a-changed-source-is-reported`, `a-changed-bundle-is-reported`, `a-set-without-a-ledger-is-refused`, `a-missing-bundle-is-reported`, `a-bundle-the-ledger-does-not-name-is-reported`, `a-ledger-this-build-cannot-read-is-refused`, `a-changed-ledger-is-reported`, `a-ledger-without-its-digest-is-reported`. Each declares its exit status, code, `source` path and message text; `test_each_verification_fixture_declares_the_status_its_run_returns` holds them in process too.

Result: passed.

## Example Check

`test_the_example_s_published_set_verifies`: the installed `pf` publishes `example/build-ledger` with `--ledger`, `pf --verify out/entry.bundles` exits `0` with both streams empty, and after `rules.md` is edited reports `rules.md` with `E_LEDGER_MISMATCH`, exit `1`.

Result: passed.

## Full Checks

`make check` at the tested head, with `PROSIFORM_BUILD="uv run --project <unit checkout>/src --frozen pf"`, outside `sbx`: every target passed, `test` with 2299 tests, `harness` with 1521, `corpus` with 929 fixtures; `conformance` and `independence` hold the two new codes to the design and the build's `-C` listing.

## Review

OpenAI Codex, through the local `codex` CLI in a read-only session, reviewed the branch at `787632fe1` against the Verification section, verdict changes required. Each finding was reproduced or read against the code:

| Finding | Triage | Resolution |
| --- | --- | --- |
| A relative source path with `..` reads outside the working directory | Accepted in part | A build entered with parent segments records `../doc.md`, so refusing parent segments would refuse sets the build legitimately published. The contract now states that parent segments are walked as the build walked them and an absolute path is refused; `test_a_source_above_the_working_directory_verifies_as_the_build_read_it` |
| A collection used as a mapping key exits `4` | Accepted | `metadata.loaded` refuses it as invalid frontmatter; a REFUSALS case |
| A path holding NUL exits `4` | Accepted | An input finding, `E_SOURCE_ACCESS` for a source, `E_LEDGER_MISMATCH` for a bundle; `test_a_path_no_file_system_can_name_is_an_input_failure` |
| `schema: 1.0` and integral floats disagree with the schema | Accepted | `Exactly` and `Whole` decide numbers as JSON Schema does; the agreement test adds `1.0` and `4.0` |
| The ledger is opened before its digest | Accepted | The digest is read first; `test_the_digest_is_read_before_the_ledger` |
| A malformed digest reports the ledger | Accepted | A digest that is not the checksum line is reported by its own path; a REFUSALS case |

## Change List

| Change | Kind | State |
| --- | --- | --- |
| Added `src/prosiform/metadata.py`, `src/tests/test_cli.py`, `fixtures/manifest.schema.json`, `fixtures/README.md`, `docs/bundles.md`, `docs/glossary.md`, `docs/selection.md`, `example/build-ledger/README.md` and engineering `ledger-matrix.md` to the unit's files | Declared files | Applied |
| The design's Verification section and two codes; the contract's source-path clause aligned with the build's parent-segment entries | Contract reconciliation | Applied |
| The ledger matrix's W04 rows name their Verification clauses | Contract reconciliation | Applied |
