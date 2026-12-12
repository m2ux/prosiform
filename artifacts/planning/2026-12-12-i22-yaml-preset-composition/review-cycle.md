# I22 review-fix cycle

Reviewed 2026-12-12 against Prosiform main `9daaccdab` and the previous planning revision `8de62d21a`. The cycle was limited to five passes.

| Pass | Findings | Disposition |
| --- | --- | --- |
| 1 | 5 | Applied second-review findings: invocation snapshot, pre-filter carriage, bounded work, exact-name lookup, JSON and paired-run evidence. |
| 2 | 3 | Accounted for ledger bytes/help and frozen controls, provenance and ancestry work, and discovery-only source capture with fatal mutation handling. |
| 3 | 2 | Separated selector-located work crossings from source-byte crossings, assigned the normative budget table, and made mixed inspection modes refuse before command dispatch. |
| 4 | 1 | Matched the explanation fixture's planned Markdown filename to the golden JSON document and selector-origin paths; reran the check with the existing unchanged E01 W01 file. |
| 5 | 0 | Independent cross-check of the source baseline, tracker format, dependency graph, manifest reach, ledger inventory, explanation coordinates and decided behavior found no remaining actionable plan gaps. |

## Resulting decisions

- Build, discovery and inspection share an invocation snapshot for YAML they reach. A consuming traversal accounts for its own work and input. Snapshot failures precede publication and propagate through speculative choice handling.
- Plain deferral candidates come from unfiltered run names before role-dependent name normalization decides carriage. The integration control follows the link the first run publishes.
- The existing budget mechanism gains `import-steps` with a default of 65,536. It bounds selector matching, expanded edges and provenance work. The current 21 expected ledger outputs account for the new invocation budget. The prior contract corpus and stored verification inputs serve as comparison controls.
- `pf --explain-preset PRESET DOC` names one exact authored key. The option takes the name before the document so existing option parsing supports `--explain-preset=-name`. The [nested diamond](explanation.md#nested-diamond-specimen) pins the JSON shape and physical origin coordinates.

The tests and release comparisons in the work items are delivery checks. Plan verification covers the four issue bodies, the task dependency graph, the ledger fixture inventory and the explanation specimen.
