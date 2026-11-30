# Prosiform 0.38.0 Release Validation

Release head 832d1d7779be7e79ac4780c94e6b1b9c40c8e1c5 is compared with main 58516ef1deba110d1f755fac482b42cddad787a4. The complete release diff changes README.md, src/pyproject.toml and src/uv.lock. Package and lock declare0.38.0; README describes its substitution metadata. All24 compiler modules match the reviewed main source byte-for-byte.

## Current Checks

- 2,192 compiler tests, 1,487 harness tests and all914 corpus fixtures pass.
- Lock, lint, format, types, reachability, installed-wheel smoke, layout, tables, vocabulary, invocation, conformance and independence checks pass.
- All906 deterministic evaluation tests pass in141.05 seconds; no model context starts.
- Online references resolve across463 documents.
- The release-tag check runs again on the actual merge with both annotated tags present before publication.

## Compatibility

The published contract/v0.36.0 corpus has710 fixtures. Against the0.38.0 build,582 pass and128 fail. The complete failed observations remain in previous-corpus.log; these are expected compatibility differences, not a passing old-corpus claim. Source and build tags identify8cedda4cc06b0486168addc05f057161192a22a6 as that historical release.

The release ships F43 local inline labels, I20E01 local choice groups/named picks and I20E02 entry-owned configuration. Substitution uses nested scope/pairs metadata; list-shaped declarations are refused. Before1.0, the repository policy advances the minor for observed incompatibility. The user states0.37 is already used and explicitly selects0.38.0. The initial local0.37 preparation remains retained, with no0.37 release PR or tag publication.

## Board Synchronization

Board18 has199 items:183 closed issues all show Done, with no closed/status discrepancy. All16 open initiative/epic records pass the sync inspection without missing issue inputs or unmatched/unreadable delivery findings. The full602-PR collection has237 Development links. Queue computation proposes no status writes: E02 is Done, E03 Ready and E04 Backlog. Existing unprioritized backlog initiatives remain there.

I20AC8 andAC9 are verified and ticked from the merged E02 profile/metadata evidence. Other criteria remain open for their undelivered ledger/import owners. The user’s I02 work is held during this release; its existing product edits, baseline compilers and trial evidence remain intact.

## Publication Boundary

Only a passing release PR is merged. Annotated contract/v0.38.0 and python/v0.38.0 name that same merge on main. Before pushing tags, verify reported version, tag consistency, merge tree identity and current CI. After publication install the exact Python tag and verify its VCS commit and all installed module bytes. Native source-bound evidence remains attributed to its original revision; no new performance result is claimed.
