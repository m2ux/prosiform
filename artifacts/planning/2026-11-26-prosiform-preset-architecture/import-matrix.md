# Import Matrix

Each case of the [deterministic matrix](specimen-matrix.md#deterministic-matrix)'s Imports line, with the fixture or test module that carries it and its expected outcome and code. The clauses are [Preset imports](../2026-10-17-prosiform-v1/design.md#preset-imports) and the [coverage](import-contract.md). Fixtures are corpus manifests on main under `fixtures/imports/` and `fixtures/listing/`; a case no source tree states alone is carried by the test module named in its row. Tasks are named by their I20:E04 ids. A build naming a `controls/` tree runs the [frozen control](../2026-11-30-869-i20-e04-w00-pure-import-contract-and/controls/) of that name, whose inline counterpart pf 0.39.0 bundles today.

## Fixtures

| Fixture | Task | Build | Expected |
| --- | --- | --- | --- |
| `an-imported-preset-bundles-as-its-inline-control` | W02 | `controls/proposed`: `pf -o bundles entry.md` | Exit 0, standard error empty, bundles equal to `controls/inline`'s: `0a0fe4af…` and `22be3e89…` |
| `a-missing-import-target-is-refused` | W02 | `controls/refusals`: `pf missing-source.md` | `E_TARGET_NOT_FOUND`, exit 1, at the entry; no run folder |
| `an-impure-import-target-is-refused` | W02, W04 | Entry imports a settings preset declaring a receiving role | `E_INVALID_CONVERSION_METADATA`, exit 1, with the impure field as `related` |
| `an-import-cycle-is-refused` | W02, W04 | Entry imports a preset that starts a cycle between two settings files | `E_IMPORT_CYCLE`, exit 1, with the cycle's import entries |
| `conflicting-imported-values-are-refused` | W02, W04 | Entry imports conflicting settings presets | `E_INVALID_USAGE`, exit 2, with both declarations |
| `an-imported-pair-no-importer-names-warns-once` | W02 | Two importers of one preset holding two pairs, one importer naming one key and neither naming the other | Exit 0; one `W_SUBST_UNUSED` for the unnamed key, naming its declaring document and preset; none for the key one importer names |
| `imported-presets-retain-origins` | W02, W04 | `pf --presets` on a document that imports settings | Exit 0, with the imported pair and its settings file and preset as origin, and no folder written |

## Each Case

| Case | Carried by | Task | Expected | Code |
| --- | --- | --- | --- | --- |
| **Lexical origins** | | | | |
| An imported key resolves from its declaring file's folder | `an-imported-preset-bundles-as-its-inline-control` | W02, W04 | `rules.md` in `shared/settings.yaml` names `shared/rules.md` | — |
| An imported substitute resolves from its key's folder | `an-imported-preset-bundles-as-its-inline-control` | W02 | `strict-rules.md` names `shared/strict-rules.md` | — |
| An imported key in another folder than its declaration: `settings/shared.yaml` mapping `../rules/base.md` to `strict.md` | `test_preset_imports.py` | W02, W04 | The key names `rules/base.md` and the substitute `rules/strict.md` | — |
| An imported exact-section key is looked up before a whole-document key | `test_preset_imports.py` | W02 | The section's substitute | — |
| An imported level's ledger origin | `test_ledger.py` | W02, W04 | `levels` row `declared: "shared/settings.yaml"`, `preset: "models"`, `imports` naming `entry.md` `default` | — |
| An imported pair's ledger origin | `test_ledger.py` | W02 | `substitutions` row as `specimens/imports/proposed/ledger.yaml` states it | — |
| An equal local and imported pair | `test_ledger.py` | W02, W04 | Exit 0; one row, `shared/settings.yaml` `strict` first by path order, `worker.md` `default` under `also` | — |
| A declaration reached along two chains | `test_preset_imports.py` | W02 | One origin; no `also`; its `imports` lists each importing preset once, in first-reached order | — |
| A settings target captured as metadata | `test_ledger.py` | W04 | Its `sources` row has `use: "metadata"` | — |
| One preset importing another in the same settings file | `test_preset_imports.py` | W02, W04 | Resolved as any import | — |
| **Target selection** | | | | |
| A name differing in case and surrounding space | `a-normalized-import-name-selects-one-complete-preset` | W04 | ` Strict ` selects `strict` | — |
| A missing source | `a-missing-import-target-is-refused` | W02 | Refused at the entry | `E_TARGET_NOT_FOUND`, 1 |
| A preset the target does not declare | `an-import-naming-a-preset-prefix-is-refused`, `an-import-of-an-empty-settings-mapping-is-refused` | W04 | Refused, the declared presets listed | `E_TARGET_NOT_FOUND`, 1 |
| A nonmapping settings root or preset value | `an-import-target-with-a-sequence-root-is-refused`, `an-import-target-with-a-scalar-preset-is-refused` | W04 | Refused at the malformed declaration | `E_INVALID_CONVERSION_METADATA`, 1 |
| An import naming `default` or a file declaring it | `an-import-naming-default-is-refused`, `an-import-target-declaring-default-is-refused` | W04 | Refused at the import entry | `E_INVALID_CONVERSION_METADATA`, 1 |
| The named preset alone | `a-normalized-import-name-selects-one-complete-preset` | W04 | Its settings flatten into the receiver | — |
| A settings file read for its declarations | `an-imported-preset-bundles-as-its-inline-control` | W04 | Bundles match the inline settings control | — |
| A name matching two declarations, `strict` and `Strict` | `an-import-name-matching-two-presets-is-refused` | W04 | Refused, both declarations `related` | `E_INVALID_CONVERSION_METADATA`, 1 |
| A malformed list or entry, or a `path` or `preset` that is no non-empty string holding no line break | `test_preset_imports.py` | W02 | Refused at the entry | `E_INVALID_CONVERSION_METADATA`, 1 |
| A path without the settings suffix | `a-markdown-import-target-is-refused`, `a-yml-import-target-is-refused` | W04 | Refused at the entry | `E_INVALID_CONVERSION_METADATA`, 1 |
| An import path carrying a scheme, authority, query or fragment, or ending in a folder | Import corpus path refusals | W04 | Refused at the entry | `E_INVALID_CONVERSION_METADATA`, 1 |
| An absolute or drive-relative path | `a-root-relative-import-path-is-refused`, `a-drive-relative-import-path-is-refused` | W04 | Refused | `E_SOURCE_OUTSIDE_ROOT`, 1 |
| A symbolic-link target | `an-import-target-symlink-is-refused`, `an-import-directory-symlink-is-refused` | W04 | Refused | `E_SOURCE_SYMLINK`, 1 |
| A target changed before publication | `test_preset_imports.py` | W04 | Refused | `E_SOURCE_CHANGED`, 1 |
| A `subst` pair naming the import path | `test_preset_imports.py` | W02 | The import reads the named path | — |
| **Purity** | | | | |
| A target stating `group` | `an-impure-import-target-is-refused` | W02 | Refused | `E_INVALID_CONVERSION_METADATA`, 1 |
| A target stating `choice`, `stub`, `brief`, `level` or `subst.scope` | Import corpus purity refusals | W04 | Each refused, the field as `related` | `E_INVALID_CONVERSION_METADATA`, 1 |
| **Cycles** | | | | |
| Two settings files importing each other | `an-import-cycle-is-refused` | W02, W04 | Refused with the cycle's chain and entry coordinates | `E_IMPORT_CYCLE`, 1 |
| A preset importing itself | `test_preset_imports.py` | W02 | Refused | `E_IMPORT_CYCLE`, 1 |
| **Conflicts** | | | | |
| Two imports mapping one key apart | `conflicting-imported-values-are-refused` | W02 | Refused | `E_INVALID_USAGE`, 2 |
| An import and the receiving preset's own pair apart | `test_preset_imports.py` | W02 | Refused; `controls/refusals/local-conflict.md` | `E_INVALID_USAGE`, 2 |
| Two imports mapping one level apart | `test_preset_imports.py` | W02 | Refused | `E_INVALID_USAGE`, 2 |
| A nested import and a direct one apart | `test_preset_imports.py` | W02 | Refused | `E_INVALID_USAGE`, 2 |
| Two imports stating one value | `test_preset_imports.py` | W02 | Exit 0, both origins | — |
| `default` and a selected preset each importing one key apart | `test_preset_imports.py` | W02 | Exit 0; the selected preset's substitute | — |
| Two presets one tag list selects, each importing one key apart | `test_preset_imports.py` | W02 | Refused, both declarations | `E_INVALID_USAGE`, 2 |
| Two including references whose selected presets import one key apart | `test_preset_imports.py` | W02 | Refused, both presets | `E_INVALID_USAGE`, 2 |
| An imported writer-local pair beside an entry run pair and a stub pair for one key | `test_preset_imports.py` | W02 | The stub's substitute; then the run pair's without the stub; then the local one | — |
| Imported levels apart on a preset the entry does not put in force | `test_preset_imports.py` | W02 | Refused: flattening precedes reach | `E_INVALID_USAGE`, 2 |
| **Scope and reach** | | | | |
| Ordinary document scope through a dispatch | `an-imported-preset-bundles-as-its-inline-control` | W02 | The worker's links routed; the entry's not | — |
| A run-scoped entry preset receiving imported pairs | `test_preset_imports.py` | W02 | `controls/run-scope/proposed` bundles as `controls/run-scope/inline`: `8ef05d2e…`, `22be3e89…` | — |
| A stub receiving imported pairs | `test_preset_imports.py` | W02 | `controls/stub/proposed` bundles as `controls/stub/inline`, one `W_SUBST_USED` | — |
| A stub receiving imported pairs without `scope: run` | `test_preset_imports.py` | W02 | Refused | `E_INVALID_CONVERSION_METADATA`, 1 |
| A run-scoped receiving preset activated off the entry, fresh and cached | `test_preset_imports.py` | W02 | Refused; a stub `E_STUB_OFF_ENTRY`, 1 | `E_INVALID_USAGE`, 2 |
| A document-scoped receiving preset off the entry | `an-imported-preset-bundles-as-its-inline-control` | W02 | The worker's `default` imports and routes | — |
| Imported `levels` on the entry | `an-imported-preset-bundles-as-its-inline-control` | W02 | ` on gpt-6.1-sol` on the dispatch | — |
| Imported `levels` on a dispatched target | `test_preset_imports.py` | W02 | No effect on any published model | — |
| A composed copy and a brief under an importing preset | `test_preset_imports.py` | W02 | Each copy routed by its own presets' imports | — |
| A plain deferral to a target whose import is missing | `test_preset_imports.py` | W02 | Exit 0: the deferral resolves no import | — |
| The later run whose entry is that deferred target | `test_preset_imports.py` | W02 | Refused: that run resolves the import | `E_TARGET_NOT_FOUND`, 1 |
| A `?group` deferral whose target's group is relevant through an imported pair | `test_preset_imports.py` | W02 | The request validates; with the import missing, refused | `E_TARGET_NOT_FOUND`, 1 |
| A `?group` deferral whose target's resolved imports map one level apart | `test_preset_imports.py` | W02 | Refused: the flattened preset is validated, though its levels publish nothing in this run | `E_INVALID_USAGE`, 2 |
| An alternative whose imported pair routes selected content | `test_preset_imports.py` | W02 | The group is relevant | `E_ALTERNATIVE_UNRESOLVED`, 2, where unpicked |
| **Warnings and budgets** | | | | |
| An imported pair no importer names | `an-imported-pair-no-importer-names-warns-once` | W02 | One warning | `W_SUBST_UNUSED`, 0 |
| A pair one of two importers names | `an-imported-pair-no-importer-names-warns-once` | W02 | No warning | — |
| A run-scoped imported pair the entry never names and a dispatched child uses | `test_preset_imports.py` | W02 | `controls/run-scope/proposed`: standard error empty | — |
| A target at and one past `files`, `file-bytes` and `input-bytes` | `test_preset_imports.py` | W02 | At the limit bundles; past it refused | `E_RESOURCE_LIMIT`, 1 |
| **Listing, ledger and example** | | | | |
| Imports listed with origins | `imported-presets-retain-origins`, `a-listing-reads-yaml-import-targets` | W02, W04 | Listing includes the YAML target and the origin of each imported value | — |
| Edited settings after publication | `test_example_preset_imports.py` | W04 | Verification names the changed settings file | `E_LEDGER_MISMATCH`, 1 |
| A target recorded as read | `test_ledger.py` | W02 | `sources` row, `use: "metadata"`; the ledger held to `fixtures/ledger.schema.json` | — |
| The public example and its inline counterpart | `test_example_preset_imports.py` | W03 | Equal bundle sets | — |
