# Agent preset discovery validation

Implementation revision `8dd409e4f0deea7a06a45a46b51dcb31745924c2`, targeting Prosiform `main`.

## Entry choice response

Run this command from the [two-group fixture](https://github.com/m2ux/prosiform/tree/8dd409e4f0deea7a06a45a46b51dcb31745924c2/fixtures/choice-groups/a-partial-pick-reports-the-remaining-group/source).

```sh
pf -d json --ledger -o out '[¬ Workflow](workflow.md "?harness, ?profile")'
```

The run exited `5` with one `I_CHOICE_REQUIRED` info object. It named `workflow.md` once, listed `harness` and `profile` in `required_groups`, and gave both groups' available presets and choice lines. Adding `--pick Codex` left only `profile` in `required_groups`. Neither invocation created an output folder. Rerunning with `--pick Codex --pick Fixture` exited `0` and published the bundle, ledger and ledger digest.

## Preset discovery

`pf --presets=workflow.md` returned the same JSON value as the `presets` field in the entry choice response. Both contained just the populated `groups` category, with each alternative's name and choice line.

## JSON fixture comparison

The runner tests passed for reordered object properties and different spacing. They also verified that reordered array entries produce a path-specific difference and extra text beside a JSON response is rejected. The preset-listing fixtures declare the expected value as JSON.

## Empty generated sections

The [grouping fixture](https://github.com/m2ux/prosiform/blob/8dd409e4f0deea7a06a45a46b51dcb31745924c2/fixtures/grouping/content-beneath-an-unselected-title-sits-one-level-below-its-subsection/manifest.toml) matched the expected bundle with the empty structure pruned and no diagnostics.

## Repository checks

`make check-all` passed, including 2,392 build tests, 1,681 harness tests, and all 988 corpus fixtures. [GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/47874577812)
