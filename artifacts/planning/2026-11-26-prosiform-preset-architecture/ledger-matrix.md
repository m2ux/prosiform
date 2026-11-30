# Ledger Matrix

Each case of the [deterministic matrix](specimen-matrix.md#deterministic-matrix)'s Ledger line, with the fixture that carries it. The fixtures are corpus manifests under `fixtures/ledger/` on main; the task declaring each manifest writes its source tree and expected output. A case no source tree can state is carried by the test module named in its row. The clauses are [Build ledger](../2026-10-17-prosiform-v1/design.md#build-ledger) and the [coverage table](ledger-contract.md). Tasks are named by their I20:E03 ids: E03:W02 delivered the publication and check-mode fixtures, and E03:W04 holds the verification fixtures.

The corpus fixtures state each run's expected ledger: the ledger pf writes, held to `fixtures/ledger.schema.json`. The hand-written specimen ledgers are the frozen pf 0.36.0 record, kept because `baseline.json` and other epics cite their hashes; the contract's [Admitted Form](ledger-contract.md#admitted-form) lists each row where they differ from the build's.

## Fixtures

| Fixture | Task | Build | Expected |
| --- | --- | --- | --- |
| `a-requested-ledger-names-each-bundle-s-sources` | E03:W02 | The ledger specimen's [run](specimens/ledger/run/) tree: `pf --ledger -o bundles '[Run](entry.md "recorded")'` | The tree in the 0.38.0 mapping form, the frozen bundle hashes, and the ledger the build writes |
| `a-ledger-leaves-the-bundles-unchanged` | E03:W02 | The [valid-two-bindings](specimens/valid-two-bindings/) control: `pf --ledger -o bundles entry.md` | The bundle hashes in [baseline.json](specimens/baseline.json), and the ledger the build writes; [fixed.ledger.yaml](specimens/ledger/fixed.ledger.yaml) is the frozen 0.36.0 record |
| `a-failing-run-publishes-no-ledger` | E03:W02 | The [missing-component](specimens/missing-component/) control: `pf --ledger -o bundles entry.md` | Exit 2, the control's diagnostic, and no run folder |
| `a-check-run-writes-the-ledger-to-standard-output` | E03:W02 | The run tree: `pf -c --ledger -o bundles '[Run](entry.md "recorded")'` | Standard output equal to the first fixture's ledger; an empty `bundles` folder |
| `links-from-two-sources-to-one-bundle-are-two-rows` | E03:W02 | An entry selecting a section of a grouped document by fragment, the entry and that section each dispatching one target whose `default` names a brief and a level the entry's level map names, run with `--budget depth=4` | Two `dispatches` rows naming one bundle, a `briefs` row and brief region for each, the fragment's `lines`, the region's `group`, and the overridden budget |
| `a-requested-ledger-is-published-with-its-digest` | E03:W02 | An entry declaring two alternatives, run as `pf --ledger -o bundles '[Pick](entry.md "?")' --pick beta` | A digest `sha256sum -c` passes, `picks: ["beta"]`, and `beta` in force in `content.choices` |
| `an-unchanged-set-verifies` | E03:W04 | The first fixture's published set | Verification passes |
| `a-changed-source-is-reported` | E03:W04 | That set with a source edited | The source reported |
| `a-changed-bundle-is-reported` | E03:W04 | That set with a bundle edited | The bundle reported |
| `a-set-without-a-ledger-is-refused` | E03:W04 | A run folder written without `--ledger` | Refused for its missing ledger |
| `a-missing-bundle-is-reported` | E03:W04 | That set with a bundle removed | The bundle reported |
| `a-bundle-the-ledger-does-not-name-is-reported` | E03:W04 | That set with a bundle added | The bundle reported |
| `a-ledger-this-build-cannot-read-is-refused` | E03:W04 | That set with a ledger stating `schema: 2` and its digest rewritten | Refused before any other file is opened |
| `a-changed-ledger-is-reported` | E03:W04 | That set with the ledger edited and its digest kept | The ledger reported |
| `a-ledger-without-its-digest-is-reported` | E03:W04 | That set with `ledger.yaml.sha256` removed | The missing digest reported |

## Each Case

| Matrix case | Carried by | What it holds | Clause |
| --- | --- | --- | --- |
| Selected and unselected output | `a-ledger-leaves-the-bundles-unchanged` | The same command line with and without `--ledger`: the ledger and digest appear only with it | Build ledger: Publication |
| Default and named ordering | `a-requested-ledger-names-each-bundle-s-sources` | `presets: ["default", "alpha", "small"]` and `["default", "recorded"]`; `selected` in declaration order | Build ledger: Order |
| Whole and fragment selection | `a-requested-ledger-names-each-bundle-s-sources`, `links-from-two-sources-to-one-bundle-are-two-rows` | Whole bodies and one section's `lines` | What the ledger records: `content` |
| Layout | `links-from-two-sources-to-one-bundle-are-two-rows` | `group` with `name` and `depth` on the grouped region, absent on the others | What the ledger records: `content` |
| Source hashes | `a-requested-ledger-names-each-bundle-s-sources` | Each source's hash, `content` and `metadata` uses, and no row for the redirected keys | What the ledger records: `sources` |
| Ordinary and stub substitutions | `a-requested-ledger-names-each-bundle-s-sources` | Routing pairs on the stage bundles; the stand-in on the entry bundle; the `recorded` stub | What the ledger records: `substitutions`, `stubs` |
| Briefs | `links-from-two-sources-to-one-bundle-are-two-rows` | A `briefs` row and the brief's `content` region in the dispatching bundle | What the ledger records: `briefs` |
| Dispatch, deferral and pick targets | `a-requested-ledger-names-each-bundle-s-sources`, `a-requested-ledger-is-published-with-its-digest` | A picking dispatch's `choices`; a deferral's `carries` and `published`; an entry's pick | What the ledger records: `dispatches`, `deferrals` |
| Levels and models | `a-requested-ledger-names-each-bundle-s-sources` | The level map row; `level` and `model` on the dispatch and the dispatched bundles | What the ledger records: `levels` |
| The invocation | `a-requested-ledger-names-each-bundle-s-sources`, `links-from-two-sources-to-one-bundle-are-two-rows`, `a-requested-ledger-is-published-with-its-digest` | A link entry as written, an overridden budget beside the defaults, a pick | What the ledger records: `invocation` |
| Check-mode output | `a-check-run-writes-the-ledger-to-standard-output` | The ledger on standard output, no digest and no bundle written | Build ledger: Check mode |
| Serialization and publication refusal | `a-failing-run-publishes-no-ledger`; `src/tests/test_ledger_publication.py` for a ledger the run cannot serialize, a folder it cannot write, and the ledger or digest write failing once the bundles are staged | No bundle, ledger or digest published, and an earlier set left standing; exit 3 with `E_PUBLICATION_FAILED` where publication fails | Build ledger: Publication |
| Unchanged Markdown bytes | `a-ledger-leaves-the-bundles-unchanged` | Bundle hashes equal to the frozen baseline | Build ledger: Unchanged bundles |
| Links from two sources reaching one bundle | `links-from-two-sources-to-one-bundle-are-two-rows` | Two rows, one for each source writing the link | What the ledger records: `dispatches` |
| An unchanged set | `an-unchanged-set-verifies` | Success | Verification: Exit status |
| A source-changed set | `a-changed-source-is-reported` | The differing source path | Verification: Sources |
| A bundle-changed set | `a-changed-bundle-is-reported` | The differing bundle path | Verification: Bundles |
| A ledgerless set | `a-set-without-a-ledger-is-refused` | Refusal | Verification: Reports |
| A missing bundle | `a-missing-bundle-is-reported` | The missing bundle | Verification: Bundles |
| An unlisted bundle | `a-bundle-the-ledger-does-not-name-is-reported` | The unlisted bundle | Verification: Bundles |
| A ledger the build cannot read | `a-ledger-this-build-cannot-read-is-refused` | Refusal naming the schema number | Verification: The ledger read |
| A ledger differing from its digest | `a-changed-ledger-is-reported` | The ledger reported | Verification: The digest first |
| A ledger with no digest | `a-ledger-without-its-digest-is-reported` | The missing digest reported | Verification: The digest first |

## Beyond The Corpus

`src/tests/test_example_build_ledger.py` (E03:W03) runs the public `example/build-ledger` through the installed `pf` with `--ledger` and `-c --ledger`, and holds its ledgers to the schema and to the facts the example's README states.

`src/tests/test_ledger_verify.py` (E03:W04) publishes the first fixture's tree, changes one file of the set for each case above, and holds each reported path to the file changed and each exit status to the contract. It also holds a ledger refused before any source or bundle is opened, a source reached through a symbolic link or leaving the working directory, a bundle that is a symbolic link, every difference reported in a diagnostic of its own, `--verify` beside any other option, the build's ledger reader and `fixtures/ledger.schema.json` to the same accept or refuse decision over every one-value change the schema decides, and the public example's published set verifying through the installed command.

Cases the projection's own tests carry in `src/tests/test_ledger.py`, over real builds:

- One command line run twice over one tree writes the same ledger bytes, and the projection writes the same bytes from the same records captured in another order.
- A source whose file name holds `#`, selected by fragment, reads back by the reference grammar.
- Two composed copies routing one key to two substitutes write two rows in the contract's order.
- A preset named `off` or `no` reads back as a string.
- Two selected presets stating one substitute write one row, the further origin under `also`.
- The ledger parses under the frontmatter reader's rules and validates against the schema.
- Each warning the first fixture's build raises is absent from its ledger, and no row carries a line number.
