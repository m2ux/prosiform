# F46 Preset declaration and fragment refusal order

The References page describes the compiler's order for validating declarations, checking fragments and resolving selected presets. [Issue #918](https://github.com/m2ux/prosiform/issues/918) · [Pull request #933](https://github.com/m2ux/prosiform/pull/933)

## Corpus

The corpus passed all 988 fixtures on `5ccbc238fc586aee2f11322203ba557aeda9b083`. The new fixture runs `pf -c guide.md#missing` and expects exit 2 with `E_INVALID_USAGE` at the duplicate substitution key. This verifies AC1.

The existing selector fixture passed with a missing fragment reported ahead of an unknown selector. A direct probe with a missing YAML import and a missing fragment reported the missing settings file.

The run configuration fixture reports `E_INVALID_USAGE` for the conflicting substitutions, and the nested stub fixture reports `E_STUB_OFF_ENTRY`. Both references also name missing fragments. The composition fixture reports `E_AMBIGUOUS_SOURCE_HEADING` ahead of its alternative selection error.

## Documentation and source checks

The prose and vocabulary checks passed. The online link check resolved every reference across 487 documents, including the new fixture link. Ruff lint and format checks passed for `src/prosiform/cli.py`, and `git diff --check` passed for the full diff.
