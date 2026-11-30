# W02 Validation

Tested head: `1e8538e0db5ac2c11e56c99c254b291332fcb818`. Branch `i20/e04/w02-nested-origins-refusals-and`, base `i20/e04/main` at `3e9da5fe7` (pf 0.39.0). Integration tests are in `src/tests/test_preset_imports.py`, ledger origin tests in `src/tests/test_ledger.py`, listing tests in `src/tests/test_preset_listing.py`; fixtures are corpus manifests under `fixtures/imports/` and `fixtures/listing/`.

## AC3 — Origins, Scope And Refusals

### Fixtures

| Fixture | Matrix rows | Outcome |
| --- | --- | --- |
| `imports/an-imported-preset-bundles-as-its-inline-control` | Lexical origins of key and substitute; no body; ordinary document scope through a dispatch; a document-scoped receiving preset off the entry; imported `levels` on the entry | Exit 0, no diagnostic, bundles byte-equal to `controls/inline` (`0a0fe4af…`, `22be3e89…`) |
| `imports/a-missing-import-target-is-refused` | A missing source | `E_TARGET_NOT_FOUND`, 1, at `missing-source.md:5:9` |
| `imports/an-impure-import-target-is-refused` | A target stating `group` | `E_INVALID_CONVERSION_METADATA`, 1, naming `prosiform.routed.group` |
| `imports/an-import-cycle-is-refused` | Two documents importing each other | `E_IMPORT_CYCLE`, 1, chain `cycle-a.md first -> cycle-b.md second -> cycle-a.md first`, at `cycle-a.md:9:9`, related `cycle-b.md:5:9` |
| `imports/conflicting-imported-values-are-refused` | Two imports mapping one key apart | `E_INVALID_USAGE`, 2, at `settings.md:9:11`, the other declaration related |
| `imports/an-imported-pair-no-importer-names-warns-once` | An imported pair no importer names; a pair one of two importers names | Exit 0; one `W_SUBST_UNUSED` for `notes.md` naming `prosiform.strict in 'shared/settings.md'`; none for `rules.md` |

### Tests (`test_preset_imports.py`)

| Test | Matrix row or requirement | Code |
| --- | --- | --- |
| `test_a_malformed_import_list_or_entry_is_refused_at_the_entry` | A malformed list or entry, a `path` or `preset` that is no non-empty single-line string | `E_INVALID_CONVERSION_METADATA`, 1 (a blank name matches no preset: `E_TARGET_NOT_FOUND`) |
| `test_an_imported_key_resolves_from_its_declaring_documents_folder` | `settings/shared.md` mapping `../rules/base.md` to `strict.md` | — |
| `test_an_imported_section_key_is_looked_up_before_a_whole_document_key` | Exact-section key first | — |
| `test_one_preset_importing_another_of_the_same_document_resolves_as_any_import` | Same-document import; no `W_PRESET_UNUSED` | — |
| `test_a_chain_within_one_file_flattens_into_the_receiving_preset` | A chain within one file | — |
| `test_a_subst_pair_naming_the_import_path_leaves_the_import_reading_it` | A `subst` pair naming the import path | — |
| `test_a_declaration_reached_along_two_chains_is_one_origin` | One origin, `imports` each importing preset once in first-reached order | — |
| `test_a_preset_importing_itself_is_a_cycle` | A preset importing itself | `E_IMPORT_CYCLE`, 1 |
| `test_two_documents_importing_each_other_name_the_chain_from_the_return` | Chain, location and related | `E_IMPORT_CYCLE`, 1 |
| `test_an_import_and_the_receiving_presets_own_pair_apart_are_refused` | Local conflict | `E_INVALID_USAGE`, 2 |
| `test_two_imports_mapping_one_level_apart_are_refused` | Levels apart | `E_INVALID_USAGE`, 2 |
| `test_a_nested_import_and_a_direct_one_apart_are_refused` | Nested and direct apart | `E_INVALID_USAGE`, 2 |
| `test_imported_levels_apart_refuse_on_a_preset_the_entry_does_not_put_in_force` | Flattening precedes reach | `E_INVALID_USAGE`, 2 |
| `test_two_imports_stating_one_value_coalesce` | Two imports stating one value, different spellings | — |
| `test_default_and_a_selected_preset_importing_one_key_apart_take_the_selected` | Selected layers over `default` | — |
| `test_two_presets_one_tag_list_selects_importing_one_key_apart_are_refused` | One tag list | `E_INVALID_USAGE`, 2 |
| `test_two_including_references_whose_presets_import_one_key_apart_are_refused` | Two including references | `E_INVALID_USAGE`, 2 |
| `test_an_imported_writer_local_pair_yields_to_the_run_pair_and_the_stub` | Stub, then run pair, then local | — |
| `test_an_imported_preset_bundles_as_its_inline_control` | Inline and imported bundle equivalence | — |
| `test_a_run_scoped_entry_preset_receiving_imported_pairs_bundles_as_inline` | Run-scoped entry preset; a run pair the entry never names and a child uses, standard error empty | — |
| `test_a_stub_receiving_imported_pairs_stands_in_with_one_warning` | Stub receiving imported pairs, one `W_SUBST_USED` | — |
| `test_a_stub_receiving_imported_pairs_without_run_scope_is_refused` | Stub without `scope: run` | `E_INVALID_CONVERSION_METADATA`, 1 |
| `test_a_run_scoped_receiving_preset_activated_off_the_entry_is_refused` | Off-entry activation, fresh and cached | `E_INVALID_USAGE`, 2; stub `E_STUB_OFF_ENTRY`, 1 |
| `test_imported_levels_on_a_dispatched_target_publish_no_model` | Imported `levels` on a dispatched target | — |
| `test_a_composed_copy_and_a_brief_route_by_their_own_imports` | Composed copy and brief | — |
| `test_a_plain_deferral_resolves_no_import_and_its_later_run_does` | Plain deferral exit 0; later run refused | `E_TARGET_NOT_FOUND`, 1 |
| `test_a_selector_deferral_validates_its_targets_imports` | `?group` deferral validates; missing import refused | `E_TARGET_NOT_FOUND`, 1 |
| `test_a_selector_deferral_refuses_its_targets_imported_levels_apart` | `?group` deferral, levels apart | `E_INVALID_USAGE`, 2 |
| `test_an_alternative_whose_imported_pair_routes_content_is_relevant` | Alternative relevant through an imported pair | `E_ALTERNATIVE_UNRESOLVED`, 2 unpicked |
| `test_an_imported_pair_warns_once_where_no_importer_names_its_key` | One warning naming declaring document and preset | `W_SUBST_UNUSED` |
| `test_an_imported_preset_of_a_bundled_document_is_not_unused` | No `W_PRESET_UNUSED` | — |
| `test_a_target_counts_toward_each_budget_at_and_one_past_it` | `files`, `file-bytes`, `input-bytes` at and one past | `E_RESOURCE_LIMIT`, 1 |
| `test_a_resolver_reads_each_target_once` | Each target read once; flattening is idempotent | — |
| `test_an_import_target_changed_before_publication_refuses_the_run` | A target changed before publication, through a run | `E_SOURCE_CHANGED`, 1 |
| `test_a_second_walk_to_a_target_already_read_is_held_to_access` | A second walk to a read target through a missing or linked folder | `E_TARGET_NOT_FOUND`, `E_SOURCE_SYMLINK`, 1 |
| `test_two_receiving_presets_one_name_matches_flatten_apart` | `strict` and `Strict` receivers each keep their own imports | `E_INVALID_USAGE`, 2, where both are selected |
| `test_a_target_also_deferred_to_is_one_capture_counted_once` | An imported target also deferred to counts once toward `input-bytes` | `E_RESOURCE_LIMIT`, 1, one past |
| `test_an_equal_declaration_one_importer_uses_raises_no_warning` | Usage credits each equal declaration | — |
| `test_each_target_document_is_read_once_per_bundle` | Each target read once, instrumented | — |
| `test_a_long_acyclic_chain_within_one_file_flattens_within_the_budgets` | A 2000-preset chain resolves | — |
| `test_each_equal_declaration_warns_with_its_own_spelling_of_the_key` | One warning per equal declaration, each with its own key | `W_SUBST_UNUSED` |

## AC4 — Ledger Origins

Each tree's ledger is validated against `fixtures/ledger.schema.json` as shipped and held to its key order; the schema is unchanged. The flat import control joins `TREES`, so it also passes the round-trip, schema and byte-stability tests.

| Test (`test_ledger.py`) | Shows |
| --- | --- |
| `test_an_imported_level_is_traced_to_the_declaration_contributing_it` | `levels` row `declared: settings.md`, `preset: models`, `imports` naming `entry.md` `default` |
| `test_an_imported_pair_is_traced_to_the_declaration_contributing_it` | `substitutions` row as the specimen ledger states it |
| `test_a_target_read_for_its_presets_alone_is_a_metadata_source` | `sources` row `use: metadata` |
| `test_a_target_a_bundle_also_carries_is_a_content_source` | `use: content` |
| `test_an_equal_local_and_imported_pair_is_one_row_ordered_by_path` | One row, `settings.md` `strict` first, `worker.md` `default` under `also` |
| `test_a_declaration_reached_along_two_chains_is_one_ledger_origin` | No `also`; `imports` each importing preset once in first-reached order |
| `test_two_selected_receivers_importing_one_declaration_join_their_importers` | One origin, `imports` naming both receivers |
| `test_two_imports_stating_one_value_are_one_row_with_both_origins` | One row, `other.md` first by path, `settings.md` under `also` with its importers |

## AC6 — Listing

| Evidence | Shows |
| --- | --- |
| `listing/imported-presets-retain-origins` | `pf --presets worker.md` on the proposed control: the import of `shared/settings.md` `strict`, then its pair with `shared/settings.md strict` as origin; no folder written |
| `test_a_listing_names_each_import_and_the_settings_held_through_it` | Own settings, then each import in declaration order, then imported levels and pairs with origins; the working directory unchanged |
| `test_a_listing_refuses_an_import_as_a_run_does` | A missing target refused at the import entry |
| `test_a_setting_stated_alike_locally_and_through_an_import_lists_each_declaration` | Each declaration listed with its own spelling, the imported one with its origin |

## Full Checks

`PROSIFORM_BUILD="uv run --project <unit checkout>/src --frozen pf" make check-all` at the tested head exits 0: lock, lint, format, types, reachability (689 definitions), 2428 unit tests, 1558 harness tests, the corpus (950 fixtures, 950 pass), smoke, layout, tables, links, vocabulary, invocation, conformance, independence and releases.

Ledger independence: every corpus fixture declaring bundles, carrying no fault, no `awaiting` and no output option of its own (534 fixtures) was run twice through the build, without and with `--ledger`; the exit statuses and every bundle's bytes are identical in all 534.
