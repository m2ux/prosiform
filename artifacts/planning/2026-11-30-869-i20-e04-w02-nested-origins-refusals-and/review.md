# W02 Review

The work item's Review row requires a model of another family than the delivering session. Each pass ran the local `codex` CLI read-only (`codex exec -s read-only`) over `git diff 3e9da5fe7..HEAD`, against the design's Preset imports section, the import contract and the import matrix.

## First Pass

Over `ce1a26480`. Verdict: REVISE.

| Finding | Severity | Disposition |
| --- | --- | --- |
| F1. A cached target reused for another walk (`folder/../settings.md`) skipped no-follow access | Blocking | Fixed: each new walk to a target already read is opened under the same refusals (`imports.walked`) |
| F2. A deferred read of an imported target replaced its capture unchecked and counted its bytes twice | Blocking | Fixed: every read records its capture through one comparison (`capturing`), and a deferred read seeds the resolver |
| F3. Two receiving presets one name matches (`strict`, `Strict`) shared one cache entry | Should-fix | Fixed: flattened presets are cached by their declaration |
| F4. A selector deferral flattened the presets its title names, not those its carried run names add | Should-fix | Fixed: `requested_presets` reads the later entry's tags |
| F5. One declaration imported by two selected receivers stood twice in the ledger | Should-fix | Fixed: `metadata.coalesced` joins origins by declaration and orders them by path and position, for levels and substitutions |
| F6. Usage credited only the first of several equal declarations | Should-fix | Fixed: each declaration a used pair carries is used |
| F7. The listing dropped the imported origin of a setting stated alike locally | Should-fix | Fixed: each origin carries its declaration as written, and the listing lists each |
| F8. An import refusal precedes a missing fragment's | Should-fix | Not changed: a document's own declaration-level refusal, a preset's duplicated `subst` key, already precedes a missing fragment at the base (`pf -c doc.md#missing` reports `E_INVALID_USAGE`), since each document's metadata is validated as it is read; flattening is that validation |
| F9. Read-count test, equal-import ledger assertions, invocation prose | Nit | Fixed |

## Second Pass

Over `896ce1d17`. Verdict: REVISE.

| Finding | Severity | Disposition |
| --- | --- | --- |
| A. A long acyclic chain in one file exhausted the interpreter's recursion limit | Should-fix | Fixed: the resolver walks the import graph on an explicit stack |
| B. An unused-pair warning for a further equal declaration spelled the key as the first declaration did | Should-fix | Fixed: each origin keeps its own key |

## Third Pass

Over `1e8538e0d`. Verdict: ACCEPT. A and B correct; the first pass's fixes intact; no finding remains.

## Own Review

- Flattening happens where a source is read (`traverse.load`) and, for a selector deferral, for the presets request validation reads; a plain deferral resolves no import. Every rule then reads the flattened preset, so no second substitution engine or layer exists.
- `subst_identity` and `subst_reference` moved into `closure.py` and resolve each pair from its declaring document, `pair.location.file`, which is the receiving document for a preset's own pairs; the now unused document parameters of `defaults`, `layer` and `agreed` are removed.
- `E_INVALID_USAGE` moved to `diagnostics.py`, since the resolver reports it and cannot import the command line.
- Product documents pinned to earlier design revisions (`d7e89248c`, `25b9048ed`, `c394f2305`) move to `aaf5317a5`, the revision stating imports; `make links` resolves every anchor there.

## Plan Changes

| Change | Kind | State |
| --- | --- | --- |
| W02 work item's Component line adds the files the work also changed: `diagnostics.py`, four existing test modules, `docs/sources.md`, `docs/architecture.md`, the pinned product documents, `fixtures/README.md` and `fixtures/manifest.schema.json` | Folded work | Applied |
| Epic #869 row W02 links the delivering pull request | — | Applied by Sync Epic |
| AC3, AC4, AC6 ticks and W02 Done | — | Held for the coordinator |
| Arising issue [#918](https://github.com/m2ux/prosiform/issues/918): the stated order of declaration and fragment refusals (finding F8, predating this unit) | Arising issue | Applied |
| Placement of #918 on a board or initiative (Hoist Mode) | — | Held for the coordinator |
