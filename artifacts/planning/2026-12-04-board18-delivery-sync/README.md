# Board 18 Delivery Sync

Verification uses `main` at `65bac1019d001924b13c518ae254a429197bbed7`. Both historical delivery merges are ancestors of that revision. The current main checks passed at the same revision. [Main CI](https://github.com/m2ux/prosiform/actions/runs/47314453884/job/144977781773)

## F02 Corpus Throughput

[Issue #681](https://github.com/m2ux/prosiform/issues/681) is delivered by [PR #682](https://github.com/m2ux/prosiform/pull/682), merged to main as `5a7b9e0efa1518c2bf15b3f8b486fa686c1b2256`. GitHub reports the Development relation from both ends.

| Criterion | Verification |
| --- | --- |
| AC1 | The one-worker and default-worker corpus reports are byte-identical. Their SHA-256 is `a26930832db2fb053388269ca83314815afa1a71922d78ed7b21ffee228fa99b`. |
| AC2 | Both runs passed all 944 fixtures. |
| AC3 | The check target runs the build and check-harness tests. The Makefile gives the diagram-following tests their own eval-harness target. |
| AC4 | `make eval-harness` passed all 906 tests at the verified main revision. |

## F03 Work-tracker Example

[Issue #684](https://github.com/m2ux/prosiform/issues/684) is delivered by [PR #685](https://github.com/m2ux/prosiform/pull/685), merged to main as `db0f6a36e06337aa6b4945d246d80b33b81ebee4`. GitHub reports the Development relation from both ends.

| Criterion | Verification |
| --- | --- |
| AC1 | `pf SKILL.md` and `pf modes/plan-mode.md` each exit 0 and publish their entry bundle and two dispatch bundles from `example/work-tracker`. |
| AC2 | All four source documents declare presets. A search of their declarations finds none of the three retired keys named by the criterion. |
| AC3 | The link checker resolves every reference across the four example documents. |
| AC4 | The production build at the verified main revision passes all 944 fixtures. |

## Board Readback

F02 and F03 are closed as completed and appear as Done on [Board 18](https://github.com/users/m2ux/projects/18). The closure audit verified two closed issues and two merged Development links. The board has 202 items, including 186 Done.

## Preset Configuration and Refusal Order

The follow-up sync verifies main at `60709626d9bbe62f516cc87089ba0b3291c48011`. Its tree matches the tested head of [PR #933](https://github.com/m2ux/prosiform/pull/933). All 988 corpus fixtures and the focused preset-import example, ledger and listing tests passed on main.

| Issue | Evidence | Saved result |
| --- | --- | --- |
| [E04 #869](https://github.com/m2ux/prosiform/issues/869) | [PR #916](https://github.com/m2ux/prosiform/pull/916) merged to main at `ce447391fb813d5f1060e65719fa624c4057ea73`. Its tree matches the reviewed head, and all five task rows and eight criteria hold. | Completed, Done |
| [I20 #867](https://github.com/m2ux/prosiform/issues/867) | E00 through E04 are complete. The ledger, selection, refusal, example and listing checks verify AC1–AC4 and AC7. The frozen specimen rulings and delivered epic contracts verify AC5. | E04 Done, six criteria ticked, all nine verified, completed, Done |
| [F46 #918](https://github.com/m2ux/prosiform/issues/918) | [PR #933](https://github.com/m2ux/prosiform/pull/933) merged to main. The duplicate substitution fixture verifies AC1. | AC1 ticked, completed, Done |

The closure audit verified three closed issues and both merged Development links. The full [Board 18](https://github.com/users/m2ux/projects/18) readback confirms those three status changes and 189 Done cards out of 202.
