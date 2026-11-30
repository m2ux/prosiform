# W03 Validation

Tested head: `073fb3c111dfc69c68d695d4a15494cff5352343`. Branch `i20/e04/w03-public-reuse-example-and`, base `i20/e04/main` at `49015da3e` (pf 0.39.0). The example is `example/preset-imports/`; its check is `src/tests/test_example_preset_imports.py`, which runs the installed `pf` as a process over a copy of the example.

## AC5 — Paired Example

### Bundle Equivalence

`pf --ledger -o out entry.md` from the example folder and `pf -o ../out-inline entry.md` from `inline/` each exit 0 with no diagnostic. Each writes `entry.bundles/` holding `entry.bundle.md` and `worker.bundle.md`, the imported run adding `ledger.yaml` and `ledger.yaml.sha256`:

| Bundle | Imported run | Inline run |
| --- | --- | --- |
| `entry.bundle.md` | `5c1864fc…83ca` | `5c1864fc…83ca` |
| `worker.bundle.md` | `b19edd56…ab6f` | `b19edd56…ab6f` |

### Tests (`test_example_preset_imports.py`)

| Test | Shows |
| --- | --- |
| `test_the_command_the_build_installs_is_present` | The installed `pf` is the command under test |
| `test_the_imported_and_inline_runs_write_the_same_bundles` | Both output folders hold exactly the bundle set (plus the ledger pair for the imported run), and every bundle is byte-equal |
| `test_the_bundles_read_as_the_readme_states` | The dispatch line on `opus`, the rule link routed to `#strict-review-rules`, no settings body in any bundle |
| `test_the_imported_ledger_traces_each_setting_to_its_declaration` | Ledger valid against `fixtures/ledger.schema.json`; `levels` row `declared: settings.md`, `preset: models`, `imports` `entry.md` `default`; `substitutions` row `rules.md` → `strict-rules.md`, `routing`, `document`, `declared: settings.md`, `preset: strict`, `imports` `worker.md` `default`; `settings.md` a `metadata` source, `rules.md` absent |
| `test_the_listing_names_each_import_and_its_origin` | `pf --presets worker.md` prints the import line and the pair with its origin, writing nothing |
| `test_an_import_naming_an_undeclared_preset_is_refused` | Unknown target preset: `E_TARGET_NOT_FOUND`, exit 1, at `worker.md`, naming `models` and `strict`, nothing published |
| `test_an_import_of_a_preset_stating_a_role_is_refused` | Impure target (`level` in `strict`): `E_INVALID_CONVERSION_METADATA`, exit 1, naming `prosiform.strict.level`, nothing published |

## Documentation Checks

`make vocabulary`, `make links`, `make tables`, `make invocation` pass at the tested head: the glossary's **import** entry is carried by the design, no avoided term is stated, every link and anchor (including `sources.md#imports` and `selection.md#imported-settings`) resolves.

## Full Checks

`PROSIFORM_BUILD="uv run --project <unit checkout>/src --frozen pf" make check` at the tested head exits 0: lock, lint, format, types, reachability (689 definitions), 2435 unit tests, 1558 harness tests, the corpus (950 fixtures, 950 pass), smoke, layout, tables, links, vocabulary, invocation, conformance, independence and releases.
