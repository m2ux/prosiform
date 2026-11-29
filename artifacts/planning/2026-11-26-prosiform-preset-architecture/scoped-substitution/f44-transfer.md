# F44 Scope Transfer

The user requests folding [F44 #893](https://github.com/m2ux/prosiform/issues/893) into the scoped-substitution epic. Its source issue is open and has no delivering pull request. The transfer adds no task row and does not change the proposed priority map.

## Outcome Coverage

| Source outcome | Taking epic criterion | Task |
| --- | --- | --- |
| F44 AC1: unselected included stub compiles | AC9 | W03 |
| F44 AC2: explicit off-entry selection fails with E_STUB_OFF_ENTRY and no publication | AC5 | W03 |
| F44 AC3: matching entry names do not activate a nested stub | AC9 | W03 |
| F44 AC4: entry precedence, inclusion, dispatch and deferral remain correct | AC4 | W03 |
| F44 AC5: contract, documentation and diagnostic describe selection ownership | AC6 | W04 |

W03 holds three criteria. Its joined implementation unit holds five, within the six-criterion bound. The existing declaration-failure fixture is reviewed and the entry guard's source-change and no-partial-publication boundaries remain covered.

## Disposition

[I20:E02 #894](https://github.com/m2ux/prosiform/issues/894) owns the work and cites its source. #893 is closed as not planned with a comment naming W03 and W04. Its body, criteria and discussion remain intact. This records transfer, not completed implementation; the taking criteria remain unticked.

The closed standalone hotfix has no board item. The scoped-substitution epic is its delivery owner.
