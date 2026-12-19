# W02 Verification Results

Tested [bd740c331c274b00cd297641eb2ac4de9d249225](https://github.com/m2ux/prosiform/commit/bd740c331c274b00cd297641eb2ac4de9d249225) against the W01 merge, `9d33bbe3fe44dbd65b7870b82af7e3624d15f603`. The build came from the task checkout's frozen Python environment.

## T1 Published Set Verification

The corpus compared three stored published sets with the task compiler. A change confined to an unselected key reported the source file. A substituted selection verified with the requested placeholder absent. A ledger that named an effective source without a capture reported the ledger. All three cases passed.

The independent strict replay built an entry and dispatched child. It observed separate mismatches after edits to a sibling key, the selected key, and the child bundle. It also verified the established diagnostics for a replaced symbolic link and a missing captured source.

## T2 Reader Before Source Access

The structured verification tests observed file reads through the CLI. After the checksum and ledger, a mismatched reference, malformed pointer, noncanonical effective path, invalid placement, or inconsistent serving pair stopped verification. The positive control verified an escaped filename, decoded pointer and multiline directive written by a nested source.

The independent strict replay also reported a ledger with an authored reference inconsistent with its requested pointer. Its updated checksum passed the checksum comparison and the reader reported the inconsistent evidence.

## T3 Publication Retention

The publication tests removed a selected key from either the entry or a dispatched child after a successful build. In check and build modes, the refusal preserved both existing bundles, `ledger.yaml` and `ledger.yaml.sha256` byte for byte. The independent strict replay observed the same result for a failed child rebuild.

## T4 Repository Validation

The frozen `make check` run used the task checkout's `src/.venv/bin/pf` as `PROSIFORM_BUILD` and exited successfully. All 2,698 build tests, 1,745 harness tests, and 1,054 corpus fixtures passed. Static, documentation, invocation, conformance, independence, and release checks passed.
