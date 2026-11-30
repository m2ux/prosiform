# Prosiform 0.38.0 Release Validation

Release head 832d1d7779be7e79ac4780c94e6b1b9c40c8e1c5 is compared with main 58516ef1deba110d1f755fac482b42cddad787a4. The complete release diff changes README.md, src/pyproject.toml and src/uv.lock. Package and lock declare 0.38.0; README describes its substitution metadata. All 24 compiler modules match the reviewed main source byte-for-byte.

## Current Checks

- 2,192 compiler tests, 1,487 harness tests and all 914 corpus fixtures pass.
- Lock, lint, format, types, reachability, installed-wheel smoke, layout, tables, vocabulary, invocation, conformance and independence checks pass.
- All906 deterministic evaluation tests pass in 141.05 seconds; no model context starts.
- Online references resolve across 463 documents.
- The release-tag check runs again on the actual merge with both annotated tags present before publication.

## Compatibility

The published contract/v0.36.0 corpus has 710 fixtures. Against the 0.38.0 build, 582 pass and 128 fail. The complete failed observations remain in previous-corpus.log; these are expected compatibility differences, not a passing old-corpus claim. Source and build tags identify8cedda4cc06b0486168addc05f057161192a22a6 as that historical release.

The release ships F43 local inline labels, I20 E01 local choice groups/named picks and I20 E02 entry-owned configuration. Substitution uses nested scope/pairs metadata; list-shaped declarations are refused. Before 1.0, the repository policy advances the minor for observed incompatibility. The user states 0.37 is already used and explicitly selects 0.38.0. The initial local 0.37 preparation remains retained, with no 0.37 release PR or tag publication.

## Board Synchronization

Board 18 has 199 items: 183 closed issues all show Done, with no closed/status discrepancy. All 16 open initiative/epic records pass the sync inspection without missing issue inputs or unmatched/unreadable delivery findings. The full 602-PR collection has 237 Development links. Queue computation proposes no status writes: E02 is Done, E03 Ready and E04 Backlog. Existing unprioritized backlog initiatives remain there.

I20 AC8 and AC9 are verified and ticked from the merged E02 profile/metadata evidence. Other criteria remain open for their undelivered ledger/import owners. The user’s I02 work is held during this release; its existing product edits, baseline compilers and trial evidence remain intact.

## Publication Boundary

Only a passing release PR is merged. Annotated contract/v0.38.0 and python/v0.38.0 name that same merge on main. Before pushing tags, verify reported version, tag consistency, merge tree identity and current CI. After publication install the exact Python tag and verify its VCS commit and all installed module bytes. Native source-bound evidence remains attributed to its original revision; no new performance result is claimed.

## Published Release

[Completion](completion.json) confirms both annotated tags on main merge 0b3747946077cedfa195f2af6207c388122985bb. Its tree matches the tested release head. Merge CI, tag consistency and a fresh installed-wheel smoke pass; the global pf command reports 0.38.0 and every installed compiler module matches the tagged commit. The exact tagged installation satisfies the I02 compiler gate.
