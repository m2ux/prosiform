# Repository Graph Measurement

The reviewed head is 916ed6a55300d1cf7c2f1cde6e18a8508b0b5f85; its comparison base is dd5a4817683f3f639d5dd4d9943218b1a4ed0b6f. The clean detached review checkout is indexed as prosiform-pr901-916ed with GitNexus 1.6.12.

## Measurements

- The index matches all 617 covered files. GitNexus status was checked before and after measurement; both checks identify the reviewed commit and matching content.
- The diff reports 705 changed files, 136 changed indexed symbols and 67 affected reported flows.
- Every changed symbol has a retrieved context. Every reported affected flow has an exact process-ID lookup, its declared step count and contiguous ordered rows: 345 steps in total.
- The structural diagram uses the five measured import edges among cli.py, metadata.py, closure.py and listing.py.
- Four additional shortest directed CALLS paths provide the validation, entry capture, mapping-use and inspection sequences. Their ordered symbols and edges are retained separately.

## Method Details

1. Index only the verified detached checkout with gitnexus analyze --index-only.
2. Measure the compare-scope diff against the verified merge base.
3. Retrieve context for all 136 changed symbol identities.
4. Retrieve all 67 reported processes by exact process ID using STEP_IN_PROCESS relations, ordered by step. Semantic query by process ID is not an exact lookup and was discarded.
5. Retrieve shortest directed paths for the four named explanation flows and five core import relationships.
6. Check index identity and content again before writing the overview.

Context and process queries use stored row indices plus one for editor links. The trace API exposes storage row indices too; normalized named paths add one explicitly. Code links pin the full reviewed head.

## Limits and Retained Method Errors

- The original long-lived MCP alias returned a behind staleness block after the index update; those responses were discarded. A revision-specific alias was registered and the entire measurement repeated. Its response envelopes omit the documented staleness block. Source/index identity checks before and after measurement supply freshness evidence; no missing block is represented as present.
- Process generation reports 435 of 635 entry candidates dropped, 46 walks cut by per-entry budget, three depth-capped traces and 990 callees dropped by maximum branching. No generated processes were dropped afterward and no process entries remained unexplored.
- Four symbol contexts report lower bounds: traverse.load has six dropped receiver sites, Redirects.__init__ 22, Conversion.carried one, and _substitution.fields one. These per-context counts are not a deduplicated global count.
- Five cross-language property read/write sites are unresolved. Static relationships also omit some dynamic callers. Graph coverage cannot establish absence of other runtime paths.
- The first CLI surface capture was human-readable text despite its .json suffix. The retained graph-surface.json is the parsed MCP result, not that text capture.
- Cypher parameters accept scalar values. The first array-parameter import query was refused; the retained imports.json contains the successful literal-list query's five rows.
- Named shortest paths are additional graph measurements. They do not imply every affected process contains metadata validation or listing functions; capped process generation omits those paths from the reported affected set.

## Evidence Files

- graph-surface.json: changed indexed symbols and affected process identities
- graph-contexts.json: all changed-symbol contexts
- graph-traces.json: all exact reported process traces
- graph-paths.json: four shortest directed paths with editor line coordinates
- graph-imports.json: five core module import relationships

The architecture overview uses these relationships and ordered paths. Compiler inspection and graph measurements do not establish native execution.

The first sandboxed index refresh could not write the user-level GitNexus registry. A host-permission refresh completed registration and rebuilt the interrupted index before accepted measurements. Both attempts are retained.
