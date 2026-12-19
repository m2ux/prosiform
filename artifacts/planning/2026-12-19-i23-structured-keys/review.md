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
| Share, place and replace values, including absent placeholders | AC3 | E02 AC1 and AC4–AC11, E03 AC1 and AC3, E04 AC1 and AC4 |
| Preserve literal types or refuse | AC2 | E00 AC1–AC2, E02 AC5 and AC10–AC11, E04 AC3 |
| Trace and verify contributors | AC4 | E00 AC4, E02 AC9, E03 AC1–AC5, E04 AC1 and AC3 |
| Reject unresolved local Markdown and structured targets after substitution | AC5 | E00 AC2 and AC5, E02 AC2 and AC7–AC8, E03 AC6, E04 AC4 |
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

## Review cycle

The review uses the [published plan at the start of the cycle](https://github.com/m2ux/prosiform/tree/65ef2f4dcc032f9f5d6ba8b912f2d2a403c4d8b2/artifacts/planning/2026-12-19-i23-structured-keys) and the pinned compiler. All findings fit the five approved epics and twelve work items. The resolutions need no priority or scope decision.

### Pass 1 • Resolution and precedence

- **High · Cached paths.** [closure.py:956](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/closure.py#L956) reads `self._answers.get(found.path)`. In pf 0.47.0, a declaring entry linking both `notes.md` and `absent/../notes.md` succeeded in either order in both modes with a silent file and no `absent` directory. E02 W01 checks each effective walk even on a cache hit.
- **High · Failure signal.** Initial initiative.md:45 asks only that failure “prevents publication”. Successful checks also publish nothing. I23 and E04 require nonzero exits in both modes, a located error and preservation of prior output.
- **Medium · Pair shape.** Initial design.md:50 says “An exact pair supplies the replacement key.” [closure.py:430](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/closure.py#L430) uses `found.fragment if named.fragment is None`. E02 W03 covers inherited pointers, cross-layer specificity and file swaps that must preserve the pointer.

### Pass 2 • Ledger and migration

- **High · Schema collision.** The [unsupported-version fixture:18](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/fixtures/ledger/a-ledger-this-build-cannot-read-is-refused/manifest.toml#L18) expects “states schema 2, and this build reads schema 1”. E03 W01 owns the new closed shape, the invalid-version example, checksum and corresponding reader tests. W02 owns published-set verification fixtures alongside the in-process checks.
- **High · Consumer compatibility.** [trial_run.py:49](https://github.com/m2ux/prosiform-skills/blob/acbfc0dc11f21f310bb74e72526e8399229b7499/skills/prosiform-authoring/scripts/trial_run.py#L49) requires `ledger["schema"] == 1`. E04 W02 reports compatibility separately at handoff. A passing compiler cannot establish readiness for structured trials.
- **Medium · Byte equality.** [runner.py:528](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/checks/runner.py#L528) compares `versionless` data. E03 and the installed replay compare the two byte streams directly.

### Pass 3 • Preset-only targets

- **High · Premature failure.** The [absent-document control:1](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/fixtures/mock/a-key-naming-an-absent-document-is-substituted/manifest.toml#L1) relies on “the reference is redirected before its target is read”. The user confirmed this case must succeed. With pf 0.47.0, a named preset redirected both an absent Markdown file and an absent section to `review.md#checks`. Check and build ledgers matched byte for byte and verification passed. Omitting the preset exposed the missing section. E02 and E04 now require the [paired controls](replay.md#preset-only-targets) for files, headings, data keys, late choices and broken overrides. Native data results remain pending.

### Pass 4 • Reproducibility and scope

- **High · Imported access.** [design.md:723](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L723) charges each “imported field origin” and “provenance link”. E01 now accounts for both, supplies actual decoy paths and checks that merging an implicit document scope with run scope cannot silently widen access.
- **Medium · Inactive example.** Initial replay.md:37 asks to “Run the policy specimen” without selecting the named preset. The [invocation rule](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/running/bundles.md#L75) says “Those names qualify the bundle’s file name”. The replay specifies the title, data, expected values and folder. The cross-layer fixture names the trial-qualified entry.
- **Medium · Handoff timing.** Initial replay.md:52 says “Confirm checks on that revision” without assigning post-merge ownership. E04 owns candidate results. The I23 owner confirms the merged build before the migration prerequisite can close. The prior-corpus comparison also includes the unsupported-version control.

### Pass 5 • Acceptance coverage

- **Medium · Goal trace.** [Review at pass 4, line 16](https://github.com/m2ux/prosiform/blob/5469d0e118dda97cb6f2d5947faaace4c0d31cab/artifacts/planning/2026-12-19-i23-structured-keys/review.md#L16) attributed “Preserve literal types or refuse” to E02 AC8, which covers substitution eligibility. The trace now cites the reader, literal rendering, typed overlaps and independent replay. I23 retains placement coverage and E02 explicitly covers replacement eligibility in dispatched children.
- **Checks.** The plan indexes 35 files and 12 inventories. Both source hashes and the independent routing and enumeration values match the pinned workflow-server revisions. The Markdown preset control passed on the baseline. The planned structured fixtures and candidate replay still require implementation.
