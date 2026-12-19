# E03 integration verification

Reviewed `35d497ca0faf24eb0b90e587d94fb1d4c8331ede` against `i23/main` at `9be7f2c72728b3540eb0d3847be4a69b2a6a5c36`. The integration head’s tree equals the W02 task tree that passed the Work Planner test plan.

## Acceptance criteria

| Criteria | Observations |
| --- | --- |
| AC1 | Same-line, repeated, copied, and child-only selections preserve exact requested and effective keys and occurrence positions. |
| AC2 | The exact bytes match between check mode and publication. Ordinary schema 1 output also matches the E02 baseline. |
| AC3 | Writer, configuration, and trial precedence retain exact declared keys, scope, and imported attribution. |
| AC4 | Verification identifies the original source after an unselected sibling edit and reports altered or missing inputs and bundles. A settings file selected as data has one content capture. |
| AC5 | Invalid authored identities and missing effective source evidence are refused before source or bundle reads. Valid nested and escaped paths and replaced placeholders verify. |
| AC6 | Failed parent and child rebuilds preserve the previous bundle bytes, ledger, and digest. Check mode leaves the same saved files intact. |

- [W01 test evidence](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-1029-i23-e03-w01-record-exact-contributions-in/results.md)
- [W02 test evidence](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-1029-i23-e03-w02-verify-captured-inputs-and/results.md)

## Exact integration checks

The exact merged head passed the full local check suite with 2,698 product tests, 1,745 harness tests, and 1,054 corpus fixtures. Independent replays passed on the same tree, including nested imports and lifted briefs, schema 1 byte parity, and malformed evidence before source reads. [GitHub Checks for the exact head](https://github.com/m2ux/prosiform/actions/runs/50488476626).

## Review scope

The complete Git diff, focused indexed traces and direct source inspection cover contribution projection, the closed reader, captured-file comparison, and publication. The broad candidate graph report reached its time limit. Exact graph traces connect ledger projection to each data row and verification to both the reader and capture comparison.
