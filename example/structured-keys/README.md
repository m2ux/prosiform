# Structured Keys

A review policy supplies a rating cap, shared review labels and one inline value. The entry requests paths in [policy.json](policy.json). The selected preset substitutes [trial.json](trial.json) and takes the cap from [exceptions.yaml](exceptions.yaml).

## Running It

From the repository root, with the compiler installed:

```bash
cd example/structured-keys
pf --ledger -o out '[Review](entry.md "review")'
pf -c --ledger -o out '[Review](entry.md "review")' > check-ledger.yaml
cmp check-ledger.yaml out/entry-review.bundles/ledger.yaml
pf --verify out/entry-review.bundles
```

Open `out/entry-review.bundles/entry-review.bundle.md`. Its inline contribution appears before the reusable values. The bundle links show where those values land.

```markdown
[Rating cap](#cap)
[Review labels](#labels)
[Labels again](#labels)
[Escalation](#review)
```

The bare policy link and the link to this README remain local resources and produce a portability warning for the bundle. The remote guide remains a link.

## Reading the Ledger

Check mode returns the same ledger bytes without publishing. The schema 2 ledger lists one row for each link that selected data. The cap row names the exact pair. Both label rows and the inline escalation row name the file swap.

| Written selection | Effective selection | Literal value | Placement |
| --- | --- | --- | --- |
| `policy.json#/review/rating_cap` | `exceptions.yaml#/cap` | `7` | Reusable |
| `policy.json#/review/labels` | `trial.json#/review/labels` | `["trial"]` | Shared by both labels |
| `policy.json#/review/escalation` | `trial.json#/review/escalation` | `true` | Inline |

The ledger names the `review` preset of `entry.md` as the source of both pairs. Verification checks the bytes of the entry, the replacement files and the bundle. The placeholder appears in the request rows.

## Without the Preset

Use the same entry without the title that selects `review`.

```bash
pf -c entry.md
pf -o out entry.md
```

Both commands stop at the rating cap link because [policy.json](policy.json) does not have that key. To try a missing file, work in a copy of the example and move `policy.json` out of the directory. The selected build still succeeds and the unselected one reports the missing file.

## Further Reading

The [example test](../../src/tests/test_example_structured_keys.py) runs the installed command on a fresh copy and checks the values, placement, ledger and refusal diagnostics.

- [References](../../docs/writing/references.md#structured-values) explains data pointers and which links the compiler checks.
- [Substitution](../../docs/writing/substitution.md#structured-data) explains how exact pairs and file swaps apply.
- [Ledger](../../docs/running/ledger.md) explains the output and verification.
