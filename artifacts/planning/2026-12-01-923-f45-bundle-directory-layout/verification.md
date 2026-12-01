# Verification

Target `main` at `8197ef117a8c54d24ba4ba8d006c637e332366b8`. Tested head `00101e96e747a7b6bc0bc4d690eeeca8d0c4697d`.

The implementation and local validation preceded creation of F45. The packaged specimen used the 0.39.0 source version and the same synthetic documents as the release-layout specimen below.

## Compiler And Publisher

Ran the compiler and check-harness test suites with the candidate source. **3,868 passed, one skipped.** The suites exercise entry and dispatch naming, section and preset selection, deferral rebasing, ledger validation and staged publication. The installed-command tests build and run the wheel.

Targeted lint, formatting, type, layout and vocabulary checks passed. The diagram renderer also read a nested entry through its ledger and produced the expected bundle drawing.

## Fixture Corpus

Ran all **944 fixtures**, all passing. The fixture [A Bundle Path Cannot Also Be a Directory](https://github.com/m2ux/prosiform/tree/00101e96e747a7b6bc0bc4d690eeeca8d0c4697d/fixtures/publication/a-bundle-path-cannot-also-be-a-directory) exercises refusal of a file and directory collision. The [nested dispatch fixture](https://github.com/m2ux/prosiform/tree/00101e96e747a7b6bc0bc4d690eeeca8d0c4697d/fixtures/dispatch/a-dispatched-bundle-named-from-the-working-directory) covers sibling directories, fragments and spaces.

### Public Specimen

The same fixture produces the entry bundle below. The published link to `../shared/rules__every-rule.bundle.md` resolves from the new `topic/` directory within the run folder.

- [Authored guide](https://github.com/m2ux/prosiform/blob/00101e96e747a7b6bc0bc4d690eeeca8d0c4697d/fixtures/dispatch/a-dispatched-bundle-named-from-the-working-directory/source/topic/guide.md)
- [Before — flat bundle](https://github.com/m2ux/prosiform/blob/8197ef117a8c54d24ba4ba8d006c637e332366b8/fixtures/dispatch/a-dispatched-bundle-named-from-the-working-directory/expected/topic_guide.bundle.md)
- [After — nested bundle](https://github.com/m2ux/prosiform/blob/00101e96e747a7b6bc0bc4d690eeeca8d0c4697d/fixtures/dispatch/a-dispatched-bundle-named-from-the-working-directory/expected/topic/guide.bundle.md)

## Evaluation Harness

Ran all **906 automated evaluation harness tests** with the packaged candidate, all passing. These tests exercise collection, placement and scoring of bundle sets with stubbed agents. The run validates the harness and its path handling.

## CI Follow-up

- [Initial run](https://github.com/m2ux/prosiform/actions/runs/46632484811) passed the corpus and failed when the installed-wheel smoke test looked for a flat output filename.
- [Intermediate run](https://github.com/m2ux/prosiform/actions/runs/46634058166) identified the stale path in the smoke-test fixture. Local verification also found an invocation check for the superseded naming guidance.
- Commit `f9a9fec70baabdf700900c25d75d61a580e5a7d6` contains all corrections. Full local `make check` passed, including 2,318 compiler tests, 1,551 check-harness tests, 944 fixtures and the installed-wheel smoke test. [GitHub Actions passed on the same head](https://github.com/m2ux/prosiform/actions/runs/46634390572).
