# Agent preset discovery validation

Implementation revision `91892c88f954f634b9d49d7f93b6d0582a27d132`, targeting Prosiform `main`.

## Entry choice response

From the [two-group fixture](https://github.com/m2ux/prosiform/tree/91892c88f954f634b9d49d7f93b6d0582a27d132/fixtures/choice-groups/a-partial-pick-reports-the-remaining-group/source), run:

```sh
pf -d json --ledger -o out '[¬ Workflow](workflow.md "?harness, ?profile")'
```

The run exited `5` with one `I_CHOICE_REQUIRED` info object. It named `workflow.md` once, listed `harness` and `profile` in `required_groups`, and gave both groups' available presets and choice lines. The output folder was absent. Rerunning the same command with `--pick Codex --pick Fixture` exited `0` and published the bundle, ledger and ledger digest.

## Preset discovery

`pf --presets=workflow.md` returned valid JSON. It matched the `presets` field in the entry choice response. Neither copy included substitutions, file mappings or model levels.

## Empty generated sections

The [grouping fixture](https://github.com/m2ux/prosiform/blob/91892c88f954f634b9d49d7f93b6d0582a27d132/fixtures/grouping/content-beneath-an-unselected-title-sits-one-level-below-its-subsection/manifest.toml) matched the expected bundle with the empty structure pruned and no diagnostics. The corpus passed all 988 fixtures.
