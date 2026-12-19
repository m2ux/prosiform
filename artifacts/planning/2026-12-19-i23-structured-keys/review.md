# Goal trace and delivery decisions

## Decisions

- P10 is approved. Use the Python board, integrate on `i23/main`, and merge together after verification. No numbered lanes. The approved priorities are 4 for Structured Values and Source Declarations, 3 for Data Composition, 2 for Selection Evidence and 1 for Author Verification. The value reader and declaration parser have disjoint files and may start together.
- Apply [local resolution](design.md#link-resolution) after substitution in check and build modes. Ordinary Markdown references and structured pointers must resolve by default. An exact pair beats a filename swap. A bare link to the file remains a resource. The [selection contract](design.md) covers the agreed examples and scopes.
- Keep the migration blocked through implementation. Approval and planning supply no execution evidence. The blocked initiative and decomposition epic require a verified build.

## Goal trace

| Approved outcome | Initiative | Evidence owners |
| --- | --- | --- |
| Opt in local files and isolate one mapping path | AC1, AC5 | E00 AC3–AC5, E01 AC1–AC5, E02 AC1–AC3 |
| Interpret JSON pointers and read schemas as data | AC1, AC2 | E00 AC1–AC3, E02 AC1, E04 AC1 and AC3 |
| Share, place and replace values | AC3 | E02 AC1 and AC4–AC11, E03 AC1 and AC3, E04 AC1 |
| Preserve literal types or refuse | AC2, AC5 | E00 AC1–AC2, E02 AC5 and AC8, E04 AC3–AC4 |
| Trace and verify contributors | AC4 | E02 AC9, E03 AC1–AC5, E04 AC1 and AC3 |
| Reject unresolved local Markdown and structured targets after substitution | AC5 | E00 AC2 and AC5, E02 AC2 and AC10, E03 AC5–AC6, E04 AC4 |
| Protect existing resources and preset imports | AC1, AC3, AC5 | E01 AC3–AC5, E02 AC3 and AC7, E04 AC2 and AC5 |

## Review findings and resolutions

1. A mistyped filename can bypass a file declaration. Recognise the pointer before matching declarations. Require the effective target for every selected compilation link. The [prior-corpus survey](evidence.md#missing-markdown-targets-in-the-baseline) identifies three successes expected to change.
2. A substitution can import Markdown or capture a bare link. Constrain structured replacements to eligible data and compare diagnostics with the ledger.
3. Two nested requests can disagree. Preserve direct reference semantics and check typed overlaps per bundle, including reversed order.
4. A copied brief or a cached child can gain unintended access. Test local and run scope with a same-named decoy in another directory.
5. Line numbers and generated wrappers lose identity. Store exact paths and verify original digests. Two ledger fixtures require expected YAML files in addition to bundle bytes.
6. A passing corpus can exercise the installed baseline by accident. Identify the candidate executable in both runs and record a native negative control.

## Separate changes in shared files

- E02:W01, E02:W02 stay separate so the first ordinary selection and its refusal controls work before changing placement and dispatch.
- E02:W02, E02:W03 stay separate so child scope is observable without substitution before exercising overrides in the same dispatch code.
- E03:W01, E03:W02 stay separate because verification consumes a complete ledger with a schema and reference outputs. The first change establishes those outputs.

The other shared edits are ordered by dependencies. The two independent starting epics share no implementation file.

## Publication check

Work Planner checked [the initiative](https://github.com/m2ux/prosiform/issues/1025), five saved epic bodies and twelve work items against the project declarations. The dependency and numbering checks found no problems. The test plan covers unresolved local references, successfully replaced placeholders and preserved resources. Implementation and the [candidate replay](replay.md) remain delivery work.
