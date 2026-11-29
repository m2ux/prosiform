# Goal Review

## Trace Table

| Goal clause | Initiative criteria | Epics | Epic criteria | Source requirement |
| --- | --- | --- | --- | --- |
| Scrutinise every proposed form as files before its contract | AC5 | E00 | E00 AC1–AC5 | [scope.md](scope.md) clause 1 |
| Inspect the exact effective configuration behind a build, unpublished too | AC1, AC3 | E02, E03, E01 | E02 AC1–AC5; E03 AC4; E01 AC4 | [scope.md](scope.md) clause 2 |
| Hold a published set to its record | AC6 | E02 | E02 AC7 | [scope.md](scope.md) clause 2 |
| Reuse narrowly scoped level and substitution settings | AC2, AC3 | E03 | E03 AC1–AC3 | [scope.md](scope.md) clause 3 |
| Select independent local groups through bare and named requests | AC2, AC3 | E01 | E01 AC1–AC6 | [scope.md](scope.md) clause 4 |
| List a document's choices without bundling it | AC7 | E01, E03 | E01 AC8; E03 AC6 | [scope.md](scope.md) clause 4 |
| Preserve readable authored policy and observable outcomes | AC4 | E02, E03, E01 | E02 AC6; E03 AC5; E01 AC7, AC9 | [scope.md](scope.md) clause 5 |

Every epic criterion has one delivering task row; every task has at most three criteria.

## Review Of 2026-11-27

Findings of the review against pf 0.36.0, each with its evidence and disposition.

### Baseline

- **The control was labelled as a release it was not.** `191c0cf8d` describes as `contract/v0.34.0-15`, and docs were linked at `794922d41`, `contract/v0.35.0-19`. Every label and link names 0.36.0. The five controls were re-run under `pf 0.36.0`; exit status, diagnostics and bundle hashes are identical.
- **The plan used avoided terms.** `docs/glossary.md` at 0.36.0 lists `compile` and `compiler` as terms deliberately not used, and `checks/vocabulary.py` fails a page stating one. The bodies and work items use the bundler vocabulary.

### Tracker

- **A dependency was already delivered.** #865 is a docstring hot-fix merged ahead of 0.36.0. Its edge and reference are gone.
- **One word named two things.** `fixtures/manifest.schema.json`, each fixture's `manifest.toml` and `checks/manifests.py` already hold "manifest". The file is the ledger.

### Work Items

- **No row declared a corpus fixture.** Initiative AC1 to AC3 cite the corpus. The fixture schema's `expected` holds exit status, bundles, standard-output text and diagnostics, so a fixture could not state a ledger. Each admitting row declares its fixtures, and the ledger publication row extends the fixture schema and the corpus runner.
- **An option landed apart from its table row.** `checks/invocation.py` compares the help output and the options table in both directions, and `make check` runs it. The row adding an option now states it in `invocation.md`.
- **No row moved the design link.** `checks/conformance.py` reads the contract at the README's design link and holds its codes to `pf -C` in both directions. Each admitting row moves the link and carries the code entries; verification and listing state their own clauses.
- **Example checks were declared in the wrong home.** The existing example check is `src/tests/test_example_project_lifecycle.py`. The three example checks follow it.
- **Two edges gated a row on output it does not use.** Import capture no longer waits on the ledger projection, nor the group resolver on import wiring, nor the group guide on the import guide.

### Design

- **Design points were unstated.** The specimen sets showed each with its candidate answers, and the scrutiny rulings settled them ahead of the first contract row.

### Structure

- **No stage showed the design as files.** Design Specimens is the first epic. Its three set rows start together.
- **Lanes were declined for the wrong reason.** A lane marks model class. Every row carries one of two lanes.

## Standing

The accepted forms retain their [2026-11-27 rulings](decisions.md#scrutiny-rulings-2026-11-27). The named-selector addition has an explicit E01 W00 specimen-scrutiny gate before contract text; candidate syntax is not recorded as a delivered or accepted form.

## Cross-Family Review Of The Specimen Sets, 2026-11-27

A Codex session reviewed the four sets read-only. Each finding was checked against pf 0.36.0 before it changed a file.

- **Bundle names sort by code point.** The sets stated declaration order, from a probe whose two orders agree. `docs/bundles.md` at 0.36.0 states the code-point sort, and a document declaring `zeta` ahead of `alpha` writes `doc-alpha+zeta`. The sets and the design state the released rule.
- **A check run's hashes follow its command line.** With no `-o` a deferred link is written one folder nearer, so the entry bundle differs. The check-mode specimen names the build its ledger describes, and states that a check run makes the folder `-o` names.
- **A deferred link's title is held to a rule today.** pf 0.36.0 refuses one naming an alternative beside the pick token. The choice-group set states the grouped form of that rule, and the design carries it.
- **Verification had no stated reading rules.** The verification specimen states what is read, from where and in what order.
- **A dispatch row named no source.** Each dispatch and deferral row names the source writing its link.
- **Equal values had one origin.** The point is open, with three answers, in the import set.
- **An example named a section its source lacks.** The refusal specimen says the set does not exercise that rule.
- **An exemption from the budgets is unbounded.** The cost is stated beside that answer.

## Notation Of The Ledger, 2026-11-27

The run's ledger was rendered by each candidate's library and the three renderings read back to one ledger. The hand-laid TOML the sets first showed is not what `tomli-w` 1.2.0 writes: the library indents no nested table and writes one list item to a line. `ruamel-yaml` is a dependency the build already has, and every build of the contract already reads YAML for frontmatter. The user ruled for YAML, and each ledger in the four sets is re-rendered through that library.

## What The Ledger Records, 2026-11-27

The user questioned three things the run's ledger holds: the line range a bundle carries from a source, the line a setting or link was written on, and each bundle's file name and hash. Each was first ruled out, the hashes and names to a checksum file the standard tool reads. The ledger is an output of the build and nothing an author writes, and on that ground the user restored all three, with `--verify` holding a published set to its ledger. The user then added a digest of the ledger, written beside it, so a change to the ledger itself is reported.

The line of a setting or link was dropped again on its cost. pf 0.36.0 keeps no position for a level, stub, alternative or brief, so recording one means a change to the parser, and a setting's document and preset already name it. The line range a bundle carries stays: the provenance record already holds it.

## Cross-Family Review Of The Accepted Forms, 2026-11-27

A Codex session reviewed the decisions, the design, the plan and the four sets read-only once the sets were accepted. Each finding was checked against pf 0.36.0 before it changed a file.

- **Capture the ledger states had no owner.** pf 0.36.0 keeps no position for a level, stub, alternative or brief, and one link for a dispatched bundle. The user dropped the line on that cost, and the projection row declares the dispatch record and retains each linking source.
- **Verification had no runtime reader.** The JSON Schema validator is a development dependency. The verification row states the build's own reader, the two-way folder comparison and the refusal of a ledger naming a file twice, and declares a fixture for a missing bundle, an unlisted bundle and an unreadable ledger.
- **Import resolution had no stated bound.** Each import identity resolves once. The resolver row states it, with the one warning an unused imported pair raises across a run.
- **Invalid picks read as unresolved selections.** The choice-group set names `E_INVALID_USAGE` for two picks in one group and for a pick naming a fixed group, and the wiring row declares a fixture for each.
- **A stub's origin named its preset's line.** The ledger records no line.
- **Two specimens named a wrong place.** The ledgerless case states its own working directory, and the unused-pair warning names the key as its author wrote it.
- **The schema had no rule across the three deliveries.** The user ruled for one schema, numbered 1 and whole from the ledger epic. The later epics write fields it already admits, and the schema file is the ledger epic's alone.


## Named Selector Integration, 2026-11-29

- Named pick requests extend the existing independent-group goal under initiative AC2/AC3 and E01 AC1–AC7. Every criterion retains its delivering row; W02 retains three criteria.
- W00 owns new specimen scrutiny before contract work, so the delivered E00 scope is preserved. The candidate files are not recorded as accepted or implemented.
- W01 resolves requests, W02 owns token parsing and publication, W03 owns the guide, W04 exposes existing group identities and W05 retains its bounded mechanism observation.
- E01 supplies selection facts before ledger/import implementation. E02 owns their ledger projection; E03 owns imported-origin listing. Pure imports retain their scope and admit no choice role.
- No task is added, and task numbers, lanes and native-run allowances are preserved. The subsequent E01-first directive changes dependencies and priority labels as recorded below. The deterministic matrix covers all four harness/profile pairs and invalid named requests.

## E01-First Ordering Review, 2026-11-29

- E01's ledger/import prerequisites are removed at the mechanism boundary: its own metadata and captured group selections suffice for picks and local listing.
- Later E02 projection consumes E01 W02; its publication row reconciles the already accepted ledger clauses with the groups-first admitted contract. E02 W00 stays delivered.
- E03 W02 consumes E01 W04 for the import-origin listing extension. E03 AC6 is owned by W02, which retains at most three criteria.
- The staged ledger contract cannot be pinned by a groups-only build. E01 W00 starts from the current admitted design link, and E02 W02 owns later ledger-clause admission, preserving frozen evidence and the conformance boundary.
- Priority E01=3 precedes E02=2 and E03=1, with completed E00=4. No source implementation or status advancement is implied by the label changes.
