# Effective Preset Validation

The tested task head is [bbaf2d058](https://github.com/m2ux/prosiform/commit/bbaf2d058fc012fb80fc9c4bb282c5a5e8424b54), based on the [E00 merge](https://github.com/m2ux/prosiform/commit/489c1c756a9c5e07872e9dc5cb3c030835f1c861).

## Field Equivalence And Origins

T1 covers AC1 and AC2. The [import tests](https://github.com/m2ux/prosiform/blob/bbaf2d058fc012fb80fc9c4bb282c5a5e8424b54/src/tests/test_preset_imports.py#L906) and [role fixture](https://github.com/m2ux/prosiform/tree/bbaf2d058fc012fb80fc9c4bb282c5a5e8424b54/fixtures/imports/yaml-role-settings-compose-as-inline) compare imported and inline presets. Separate controls exercise layout depth, document and run scope, a selected choice, a stub, a dispatched brief, a level, model mappings and substitution pairs. A nested equal contribution coalesces at the receiver with the physical locations of the declarations. The diamond control counts a declaration reached twice once.

## Conflicts And Publication

T2 covers AC3. The [conflict tests](https://github.com/m2ux/prosiform/blob/bbaf2d058fc012fb80fc9c4bb282c5a5e8424b54/src/tests/test_preset_imports.py#L1393) exercise inline, direct, wildcard and nested contributions. The independent default control ran in build and check mode. Both reported E_INVALID_USAGE before the default restriction, identified both YAML locations and preserved the published bundle, ledger and digest.

## Listing And Capture

T3 covers AC4 and AC5. The [listing tests](https://github.com/m2ux/prosiform/blob/bbaf2d058fc012fb80fc9c4bb282c5a5e8424b54/src/tests/test_preset_listing.py#L81) check that listing counts both reached YAML catalogs, succeeds at their inclusive aggregate budget and refuses before JSON output one byte below it. The [capture tests](https://github.com/m2ux/prosiform/blob/bbaf2d058fc012fb80fc9c4bb282c5a5e8424b54/src/tests/test_ledger.py#L1010) observe one parse, publication of a discovery-only YAML capture, successful verification, and an E_SOURCE_CHANGED refusal with no output mutation after an in-place same-length edit at the traversal handoff.

## Deferred Title Selection

T4 covers AC8. The [deferral tests](https://github.com/m2ux/prosiform/blob/bbaf2d058fc012fb80fc9c4bb282c5a5e8424b54/src/tests/test_deferred_presets.py#L119) compare the YAML stub with its inline form, verify the relevant metadata capture and run the emitted link. They check that an effective choice can suppress a carried name. An independent plain-deferral control confirms that an unrelated missing YAML source stays unread.

## Prior Corpus

The candidate passed all 1,003 current fixtures. Against E00 it passed 997 of 1,004. Six former role-purity refusals changed under effective composition. One listing fixture crossed its old one-byte input budget when YAML bytes joined the count. Against release 0.46.0 it passed 975 of 1,003, with the same seven differences plus the 21 E00 ledger cases that now record the import-work budget and its digest consequences. These comparisons use the compiler source of the task head. The final commit also supplies the raw declaration to the diagram evaluation harness.

## Repository Checks

T5 passed locally on the tested head. The full make check ran 2,438 product tests, 1,688 harness tests and 1,003 corpus fixtures. It passed the installed-wheel smoke test, online links, prose, invocation, conformance and independence. [GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/48968209042) records the pull-request run.
