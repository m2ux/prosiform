# Preset Listing and Conflict Diagnostics

[PR #932](https://github.com/m2ux/prosiform/pull/932) carries the two E04 review fixes. The comparison runs the same fixture expectations against the prior epic head `6d5b00ace2b5b9ce981cb736759a83143d823b45` and the fix head `f635e9114447fb04dba4eac4e602444a9de32c97`.

## Preset Listing

The listing uses the build's substitution syntax and identity checks for the receiving presets it flattens.

| Fixture | Observation at the fix head |
| --- | --- |
| `listing/a-listing-refuses-a-malformed-pair-in-an-importing-preset` | A query in a local substitution key returns `E_INVALID_CONVERSION_METADATA`, exit 1, at the pair. |
| `listing/a-listing-refuses-duplicate-pairs-in-an-importing-preset` | Equal keys written as `rules.md` and `./rules.md` return `E_INVALID_USAGE`, exit 2, at the second pair. |
| `listing/a-listing-reads-yaml-import-targets` and `listing/imported-presets-retain-origins` | Successful listings print imported settings and their origins. |

At the prior epic head, the malformed pair produced an internal error and the duplicate pair produced successful output. Both new fixtures pass at the fix head.

## Conflict Diagnostics

`imports/conflicting-imported-values-are-refused` expects both YAML preset names alongside their source file. The primary diagnostic locates the first declaration in `settings.yaml` and returns `E_INVALID_USAGE`, exit 2. The prior epic head used a Markdown frontmatter prefix for both YAML declarations. The fix head passes the strengthened fixture.

## Repository Checks

The console build at the fix head passed all 987 corpus fixtures. The 174 preset import, listing, example, ledger and ledger verification tests passed. Ruff and format checks passed on the two affected Python files.

The full GitHub Checks job passed on fix head `f635e9114447fb04dba4eac4e602444a9de32c97`. [PR #932 CI](https://github.com/m2ux/prosiform/actions/runs/47319361319/job/144994535661)

The three regression fixtures and the two successful listing fixtures pass on epic head `03e581e82b39f78f0bcbb341729924c0c0423435`. Git confirms that this merged head and the tested fix have identical source trees.
