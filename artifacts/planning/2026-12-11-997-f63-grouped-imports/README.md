# Grouped Imports

[Issue #997](https://github.com/m2ux/prosiform/issues/997) · [PR #998](https://github.com/m2ux/prosiform/pull/998)

An import entry is `{from: file.yaml, presets: [a, b]}`, replacing `{path, preset}`.

## Decisions

- **Shape.** `from` plus a `presets` list. A mapping keyed by file was rejected because YAML keys would hold the paths. Keeping both forms was rejected under the no-backward-compatibility rule.
- **List only.** `presets` is always a non-empty list; a bare string is refused, so the shape has one spelling.
- **Repeats refused.** Two entries of one preset resolving to one file, and one name listed twice in an entry, are both refused with `E_INVALID_CONVERSION_METADATA`. Files are compared by resolved path, names trimmed and case-folded.
- **Locations.** A refusal about the file stays at the entry, and one about a named preset moves to that name in `presets`.
- **Tracking.** A standalone issue, following #994 and #995, not a new initiative.

## Checks

`make check` with the branch's `pf`: corpus 1000/1000, build tests 2384, checks tests 1685, lint, types, format, prose and reachability.

## Arising issues

- **Contract version.** The frontmatter grammar changed. #998 ships in a release of its own once merged, a minor bump to v0.46.0 since the v0.45.0 corpus fails on the old shape.
