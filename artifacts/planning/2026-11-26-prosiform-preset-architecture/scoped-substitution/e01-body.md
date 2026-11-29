## Overview

One document can state independent local component and test choice groups, while ordinary presets remain additive and fixture stubs retain their existing role. The bundler validates each relevant axis, supports named pick tokens such as ?harness and ?profile, preserves the complete binding through any published pick, and lists a document's choices without bundling it.

## Problem

- Independent component and test selections are not represented as separately named exclusive axes in one document.
- Cardinality, conflicts, briefs and deferred or dispatched picks must remain local and observable as grouping becomes explicit.
- A document's presets and alternatives are listed only by the refusal a build without one raises.

## Proposal

- **Choices delivered first.**
  Completed specimen scrutiny is the prerequisite. Group picks, scope checks, the guide and local preset listing ship without ledger or import implementation. Later ledger work projects the delivered group facts; later imports work extends that scope and listing with imported origins.
- **Local group identity.**
  An alternative's `choice` may be a mapping whose `group` names its local exclusive axis and whose `states` holds its choice line. An alternative whose `choice` is a plain string belongs to that document's single unnamed group, under one group model.
- **A separate layout group.**
  The group field of a preset keeps its layout meaning.
- **Named pick tokens.**
  A ?group token requests a choice for that local group: ?harness and ?profile can appear together at an entry or deferral, and codex, ?profile fixes one group while leaving the other open. Bare ? leaves every otherwise unresolved relevant group open. Group names are local identifiers; a token supplies no path or preset inheritance.
- **Independent cardinality.**
  Every group affecting selected content or the entry map has one alternative in force. Ordinary presets are additive and entry stubs remain optional.
- **Bounded picking at a dispatch.**
  A named or bare pick token may leave one relevant group open while the others are explicit; a dispatch leaving several open fails with a remedy for each, and no Cartesian pick tree is published.
- **One pick for each open group at the entry.**
  The entry's pick option is repeatable, each occurrence naming one member of a requested open group. Unknown selector groups, conflicting or fixed-group requests, missing group choices and invalid picks fail with group-specific remedies.
- **Open groups at a deferral.**
  A deferred link preserves explicit alternatives and every named or bare pick token, since the run bundling it names one pick for each requested open group.
- **Unchanged neighbours.**
  Existing brief-independence, deferral and dispatch rules remain in force.
- **Observable configuration.**
  Selection and dispatch records retain local groups, chosen alternatives and their origins; the later ledger feature consumes those facts.
- **A listing without a build.**
  The proposed `--presets` option prints, as text, one document's presets, its alternatives by group with their choice lines and its stubs.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W00](https://github.com/m2ux/prosiform/commit/25b9048ed3bb710ee428c76492fa15ce772732c0) | Named-pick specimens, contract and frozen controls | AC1 | [E00:W04](https://github.com/m2ux/prosiform/issues/890) | | | ✓ |
| [W01](https://github.com/m2ux/prosiform/pull/895) | Local group resolver and cardinality | AC2, AC3 | W00 | W02 | | ✓ |
| [W02](https://github.com/m2ux/prosiform/pull/895) | Pick dispatch deferral and ledger | AC4, AC5, AC6 | W00 | W01 | | ✓ |
| [W03](https://github.com/m2ux/prosiform/pull/897) | Public two-axis example and guide | AC7 | W02 | | | ✓ |
| [W04](https://github.com/m2ux/prosiform/pull/898) | Preset listing without bundling | AC8 | W03 | | | ✓ |
| [W05](https://github.com/m2ux/prosiform/commit/3e01271d76e5e9a255fdee5e507128d555e7a1f2) | Bounded changed-pick mechanism evidence | AC9 | W03 | | | ✓ |
| [W06](https://github.com/m2ux/prosiform/commit/3082ce26d3cf590338af1980f3afd8dae4612af5) | Matched pick execution | | W04, W05 | | | ✓ |
| [W07](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-29-870-i20-e01-w07-native-child-transport-and/) | Native child transport and pick acceptance | AC11 | W06 | W08, W09 | | |
| [W08](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-29-870-i20-e01-w07-native-child-transport-and/) | Evaluation of repeated and named picks | AC12 | W04 | W07, W09 | | |
| [W09](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-29-870-i20-e01-w07-native-child-transport-and/) | Ephemeral child events and matched execution | AC10, AC13 | W06 | W07, W08 | | |

## Acceptance Criteria

- [x] **AC1.** Public synthetic two-axis sources establish independent local exclusive groups and named pick forms against the frozen baseline before their contract is written, as the specimen scrutiny record shows.
- [x] **AC2.** A build selects one alternative in every relevant local group while preserving ordinary and stub scope, as the group-selection corpus shows.
- [x] **AC3.** The local resolution service identifies invalid or unresolved requests for each local group, as the named-selector negative matrix shows.
- [x] **AC4.** Published dispatches, deferrals and briefs preserve fixed, open and chosen groups, as named-pick integration fixtures and `make check` show.
- [x] **AC5.** A dispatch leaving more than one group open is refused with a remedy for each open group, as the refusal fixtures show.
- [x] **AC6.** Named and bare pick tokens resolve their requested local groups at the entry when one `--pick` names a member of each open group, as the entry-pick fixtures show.
- [x] **AC7.** The public contract and executable two-axis examples describe bare, named and mixed fixed/open picks, as documentation and example checks show.
- [x] **AC8.** A listing of one document names its presets, its alternatives by choice group and its stubs, publishing nothing, as the listing fixtures show.
- [x] **AC9.** The changed-pick instrument has frozen source and bundle identities, calibrated receipt checks, exact unchanged-path equivalence and an adjudicated initial attempt, as the instrument and refusal record shows.
- [ ] **AC10.** One separately released matched control/candidate pair uses at most four fresh native contexts and retains both local bindings and the literal answer through actual fresh-child reads, as the source-bound observation record shows.

- [ ] **AC11.** Native observations omit provider instructions, reasoning and opaque messages before persistence, as projection regression tests and capture receipts show.

- [ ] **AC12.** The evaluation reads effective repeated and named entry picks through the compiler contract, as valid and refused real-CLI cases and the complete evaluation harness suite show.

- [ ] **AC13.** Ephemeral native children deliver effective configuration, tool, completion and cumulative usage observations through automatic parent-client attachment, as transport regressions and the source-bound native comparison show.

## References

- **R1.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture) — group semantics, controls and bounded observation plan.
- **R2.** [Declared Alternatives](https://github.com/m2ux/prosiform/issues/708) — the existing local choice and refusal contract.
- **R3.** [Dispatch Picks](https://github.com/m2ux/prosiform/issues/774) — existing pick publication and caller responsibility.
- **R4.** [Real-Use Eval](https://github.com/m2ux/prosiform/issues/734) — the existing evaluation owner; this work adds only its bounded feature specimen, not a replacement baseline.
- **R5.** [Named selector plan and candidate files](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/named-selectors-plan.md) — ?harness and ?profile scope, task ownership and the specimen gate.
