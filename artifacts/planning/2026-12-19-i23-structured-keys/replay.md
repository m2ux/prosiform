# Native selection acceptance

Run after the candidate compiler and documentation are integrated. These are expected results. The [baseline probes](evidence.md) ran on 0.47.0 and supply no passing native evidence.

## Inputs

Stage the two files from the pinned revisions in [the source baseline](evidence.md). Verify raw bytes before running. Keep the oracle separate from the test entry.

| Local name | SHA-256 |
| --- | --- |
| `workflow.yaml` | `c73e679d349e8cdfebead777bb68a6109fb86548b78bf3f6b92375cc2d53559f` |
| `workflow.schema.json` | `277064be1dbb34decbb3da8c3c390dd2d60a4d4516ce3bf696c2773a0f324244` |

Save this as `entry.md` beside the files.

```markdown
---
prosiform:
  default:
    data:
      files: [workflow.yaml, workflow.schema.json]
---
# Routing audit

[↳ Expected exits](workflow.yaml#/graph/assumptions-review)
[Permitted types](workflow.schema.json#/definitions/workflow/properties/variables/items/properties/type/enum)
[Types again](workflow.schema.json#/definitions/workflow/properties/variables/items/properties/type/enum)
```

## Expected observations

1. In a clean environment record the candidate commit, installed executable path, package digest and `pf -v`. Invoke that executable as `pf --ledger -o out entry.md`. Check exit zero and no portability or unused-pair warning. Run `pf -c --ledger -o out entry.md` and compare stdout byte for byte with the published schema 2 ledger. Check an ordinary Markdown control produces schema 1.
2. Parse the emitted literal data independently. The mapping contains only the five entries below. Its approval list retains its order. Both type links resolve to one list equal to `["string","number","boolean","array","object"]`. Exclude neighbouring routes, schema constraints and descriptions.
3. Compare the ledger to the exact source paths, digests and requested pointers. Run `pf --verify out/entry.bundles`. Edit an unrelated key in the staged schema. Verification must detect that file change. Restore its exact bytes and verify success. Change a selected value and a published bundle independently, restoring after each. Verify each failure names the altered path.
4. Remove the enum in a disposable copy. Repeat with a mistyped filename and an out-of-scope data source. In each case check both `pf -c` and a normal build. Require a located failure and byte-identical prior output. Restore the files. Repeat for an ordinary local Markdown link to an absent file and for a missing section in a declaring document. Run the [preset-only controls](#preset-only-targets).
   Check a separate control containing an existing non-declaring Markdown file, image, bare data link and remote URL. All remain as authored without fetching remote data.
5. Run the [policy specimen](design.md#scope-and-substitution) with deliberately distinct policy, trial and exception values. Inspect the selected sources, positions, substitutions and warning set. The cap comes from the exact override. Other selected keys keep their pointers in the swapped file. The bare link remains a resource, so the mixed example can legitimately warn about resource portability.
6. Run `make check` with `PROSIFORM_BUILD` pointing to this executable. In a separate worktree of the previous contract tag run `make corpus` against the same executable. Record the tag and every difference, including the [three baseline cases](evidence.md#missing-markdown-targets-in-the-baseline). Confirm the release impact under the versioning policy. A baseline executable or a generated Markdown adapter invalidates this evidence.

```json
{
  "needs-comprehension": "codebase-comprehension",
  "needs-plan-revision": "plan-prepare",
  "needs-further-discussion": "assumptions-review",
  "review-mode": "lean-coding-audit",
  "assumptions-approved": ["contract-tests", "implement"]
}
```

## Preset-only targets

Use an isolated folder. Save this as `entry.md`. Write `{"review":{}}` to `policy.json` and `cap: 7` to `exceptions.yaml`.

```markdown
---
prosiform:
  default:
    data:
      files: [policy.json, exceptions.yaml]
  review:
    subst:
      pairs:
        - "policy.json#/review/cap": "exceptions.yaml#/cap"
---
# Review

[Cap](policy.json#/review/cap)
```

1. Run `pf --ledger -o out '[Review](entry.md "review")'` and `pf -c --ledger -o out '[Review](entry.md "review")'`. Require success, one numeric `7`, matching ledgers and a substitution from the written pointer to the effective pointer. Only the entry and the exception file supply bytes. Run `pf --verify out/entry-review.bundles`.
2. On the same files run `pf -c entry.md` and `pf -o out entry.md`. Both must fail at the missing key. Omit `policy.json` entirely and repeat both pairs. The selected preset still succeeds. The unselected runs now fail at the missing file. Keep its declaration throughout.
3. Restore the original with a valid cap. Supply a valid file swap as well. Remove the exception key alone and repeat the selected pair. Require failure identifying both paths and the link. Neither the original nor the file swap may rescue a broken exact override. Compare the contents and names of the last good output before and after both attempts.
4. Repeat the comparison for Markdown with a missing `current.md#checks` mapped by `current.md` to `review.md`, then a missing `rules.md#missing` mapped exactly to `review.md#checks`. Use declaring documents, with `## Checks` only in `review.md`. Test each link separately so neither masks a failure.
5. Exercise a dispatched child with a run-scoped swap set by an entry choice. While the choice is open, expect the choice response. With `--pick review`, require the child to resolve the placeholder through the selected mapping. Repeat with a choice that supplies no mapping and require a located error at the child link.

## Handoff

Store the commands, report links, observed results and candidate identity in the engineering acceptance record. Keep the migration blocked until the verified build is available from the merged revision. Confirm checks on that revision and repeat the probes against it if its inputs differ. Attach the evidence to the [migration decision](https://github.com/m2ux/prosiform-skills/issues/13) before resolving the compiler question. These checks concern compiler behaviour only. Neither skill's runtime evaluation is implied.

The [pinned authoring runner](https://github.com/m2ux/prosiform-skills/blob/acbfc0dc11f21f310bb74e72526e8399229b7499/skills/prosiform-authoring/scripts/trial_run.py#L39-L55) accepts only schema 1. Recheck its actual revision at handoff. Provide an ordinary ledger and a structured ledger with the verified compiler identity. If the runner rejects schema 2, flag the incompatibility to [I17](https://github.com/m2ux/prosiform-skills/issues/12) for resolution before structured trials. Require the runner to accept genuine evidence and reject altered source or bundle digests. Keep runner changes in the skills repository and retain the original compiler output.
