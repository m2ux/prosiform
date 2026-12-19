# E03 bounded review cycle

Reviewed [PR #1044](https://github.com/m2ux/prosiform/pull/1044) against `i23/main` at `9be7f2c72728b3540eb0d3847be4a69b2a6a5c36`.

## Pass 1

Reviewed `35d497ca0faf24eb0b90e587d94fb1d4c8331ede`. The exact-head full suite passed, as did fresh ledger round trips for all 19 successful structured-key compilation fixtures. Additional independent probes found three defects.

| Finding | Correction and verification |
| --- | --- |
| Repeated copies and lifted briefs merged the data use in their replaced opening title and omitted its callers. | The compiler records each replaced title where the copy is assembled. Repeated copy and brief regressions require separate title occurrence rows, real caller positions, and one shared reusable literal. |
| The bundle summary could credit an unused default declaration when only a copied preset served the structured pair. | The summary groups the origins of its actual structured receipts. Separate tests cover a preset-only consumer and two contexts that both serve the pair. |
| The corpus validator accepted a mismatched authored reference and uncaptured caller or substitution owner that the ledger reader refused. | Independent fixture checks compare the decoded requested identity and captured provenance relationships. Tests exercise the disagreements and retain escaped filenames, nested writers, and imported origins as valid controls. |

## Pass 2

Reviewed `8ed35d7a52d1860b1fd314f08246091145fdb3a2`. The repeated title and independent corpus controls passed. A valid pair declared identically by two selected presets still credited only its first declaration. The fix retains every coalesced structured declaration on the serving reference. Tests cover document and run scope and distinguish an alpha-only copy from a copy selecting both alpha and beta.

## Pass 3

Reviewed `d84b8b34d573a246c668e98ee6d8d06900b1d8ec`. Both independent lenses found no remaining issue. Imported pairs retain all receiving presets and both scope controls verify. A fresh run of the complete local suite passed 2,705 product tests, 1,758 harness tests, and 1,054 corpus fixtures. All 19 successful structured-key compilations retained byte-identical check and published ledgers and passed both readers. [Exact GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/50491224016)
