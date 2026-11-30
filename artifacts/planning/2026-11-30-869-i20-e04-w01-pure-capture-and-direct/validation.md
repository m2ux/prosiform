# W01 Validation

Tested head: `bf4ba76aa9f53e6c645a0b41097fa2610328dfae` on `i20/e04/w01-pure-capture-and-direct`, base `i20/e04/main` at `a2c8d8482` (pf 0.39.0). Every test named here is in `src/tests/test_import_capture.py`, whose trees restate the frozen W00 controls `proposed` and `inline`.

## Real Capture

| Test | Shows |
| --- | --- |
| `test_an_import_captures_the_named_levels_from_the_real_target` | The `models` preset of the control's `shared/settings.md`, read from disk: its levels alone, the document `shared/settings.md`, and a capture whose identity is the canonical path, whose digest is the sha256 of the file's bytes and whose size is theirs; the import identity is that path and the normalized name |
| `test_captured_levels_are_the_levels_the_inline_control_builds_with` | The `inline` control builds through `pf` with ` on gpt-6.1-sol`, and the captured levels equal the levels the build reads from the inline entry |
| `test_the_released_build_still_refuses_imports_metadata` | `pf` on the `proposed` control still exits 1 with `unknown field prosiform.default.imports`, no bundle: no public surface widens |
| `test_a_capture_carries_no_body_and_no_other_preset` | A capture holds the preset, its document and the capture record alone; no body text |
| `test_a_pure_target_stating_pairs_and_levels_is_captured` | `levels` and `subst.pairs` together are pure |

## Origins

| Test | Shows |
| --- | --- |
| `test_a_captured_setting_keeps_its_declaring_document_as_origin` | A captured pair and the preset's key keep their coordinates in `shared/settings.md` |
| `test_a_path_resolves_from_the_declaring_documents_folder` | `../shared/settings.md` from `docs/worker.md` names `shared/settings.md`, walked as `docs/../shared/settings.md` |
| `test_one_document_may_import_its_own_preset` | A preset imported from its own document is captured as any other |
| `test_a_substitution_pair_never_redirects_an_import` | A `subst` pair naming the import path does not redirect it |

## Target Selection

| Test | Matrix row | Code |
| --- | --- | --- |
| `test_a_name_differing_in_case_and_surrounding_space_selects_its_preset` | ` Strict ` selects `strict` | — |
| `test_a_name_two_declarations_match_is_refused_naming_both` | `strict` and `Strict`, both declarations `related` | `E_INVALID_CONVERSION_METADATA` |
| `test_a_preset_the_target_does_not_declare_is_refused_listing_its_presets` | The declared presets listed | `E_TARGET_NOT_FOUND` |
| `test_a_document_declaring_no_prosiform_is_refused` | A document declaring no `prosiform` | `E_TARGET_NOT_FOUND` |
| `test_a_missing_target_is_refused` | A path naming no document | `E_TARGET_NOT_FOUND` |
| `test_an_undeclared_default_is_refused_and_never_synthesized` | No default synthesized | `E_TARGET_NOT_FOUND` |
| `test_a_declared_pure_default_is_captured_alone` | A declared pure `default` captured | — |
| `test_a_named_preset_is_captured_without_the_targets_default` | The named preset alone | — |
| `test_a_path_naming_no_local_markdown_document_is_refused` | Scheme, authority, fragment, empty fragment, query, folder endings (literal and encoded `.`), a non-Markdown suffix | `E_INVALID_CONVERSION_METADATA` |
| `test_an_absolute_or_drive_path_is_refused_as_outside_the_root` | Absolute and drive paths | `E_SOURCE_OUTSIDE_ROOT` |

Each refusal is located at the import entry.

## Links and Source Change

| Test | Shows | Code |
| --- | --- | --- |
| `test_a_symbolic_link_target_is_refused` | A target that is a symbolic link | `E_SOURCE_SYMLINK` |
| `test_a_target_reached_through_a_linked_folder_is_refused` | A folder of the path that is a symbolic link | `E_SOURCE_SYMLINK` |
| `test_a_target_changed_before_publication_is_refused` | The build's own recheck passes an unchanged capture and refuses one whose target changed | `E_SOURCE_CHANGED` |
| `test_a_target_past_the_byte_budget_is_refused` | At `file-bytes` captured, one past refused | `E_RESOURCE_LIMIT` |

## Purity

`test_an_impure_target_is_refused_naming_the_field`: `group`, `choice`, `stub`, `brief`, `level` and a `subst` stating `scope` each refuse with `E_INVALID_CONVERSION_METADATA` at the entry, the field's own coordinate as `related` and named `prosiform.strict.<field>`.

## Full Checks

`PROSIFORM_BUILD="uv run --project <unit checkout>/src --frozen pf" make check` at the tested head exits 0: lint, format, types, reachability, 2359 unit tests, 1549 harness tests, the corpus (943 fixtures, 943 pass), smoke, layout, tables, links, vocabulary, invocation, conformance, independence and releases.

## Matrix Assignment

The row "a malformed list, entry, `path` or `preset`" moves its grammar half to W02: a malformed list or entry, or a `path` or `preset` that is no non-empty single-line string. That grammar reads the `imports` field, which only W02 admits, and `checks/reachability.py` refuses a function only tests reach. The path-interpretation half stays in W01, tested above.
