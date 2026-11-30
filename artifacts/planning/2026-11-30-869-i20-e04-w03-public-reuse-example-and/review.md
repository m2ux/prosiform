# W03 Review

Each pass ran the local `codex` CLI read-only (`codex exec -s read-only`) over `git diff 49015da3e..HEAD`, against the design's Preset imports section at `aaf5317a5`, the build under `src/prosiform` and `invocation.md`.

## First Pass

Over `5b7ef77b8`. Verdict: REVISE.

| Finding | Severity | Disposition |
| --- | --- | --- |
| 1. The unused-preset statements in Selection and Invocation omitted that a preset an import names counts as selected | Should-fix | Fixed: both state it |
| 2. The example README said both runs read `rules.md`, though the pair routes the link before it is read | Should-fix | Fixed: the README names the documents bundled and the one routed past |

## Second Pass

Over `206035080`. Verdict: REVISE.

| Finding | Severity | Disposition |
| --- | --- | --- |
| 3. Sources said no bundle carries a target unless a link names it, excluding an entry or receiving document that is also a target | Should-fix | Fixed: an import contributes no body; a target bundled in its own right is bundled as any source is |

## Third Pass

Over `073fb3c11`. Verdict: ACCEPT. All three fixes confirmed; no finding remains.

## Own Review

- The inline control sits in `inline/` so both runs derive the same bundle names; its pair is written `../rules.md: strict-rules.md`, since a key resolves from its declaring document's folder and a substitute from the key's.
- The worker's rule link stays authored in both forms; only where the setting is written differs.

## Plan Changes

| Change | Kind | State |
| --- | --- | --- |
| W03 work item's Component line adds `rules.md`, `strict-rules.md`, `inline/entry.md`, `inline/worker.md` and `invocation.md` | Folded work | Applied |
| Epic #869 row W03 links the delivering pull request | — | Applied by Sync Epic |
| AC5 tick and W03 Done | — | Held for the coordinator |
