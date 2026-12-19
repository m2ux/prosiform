# Structured selection contract

## Author surface

The [approved proposal](https://github.com/m2ux/prosiform/blob/c2f8fd43feb127bea15c5bca653449a43e6cbae2/artifacts/planning/2026-12-19-structured-key-selection/proposal.md) covers build-time data only. Use the [review specimen](evidence.md#observed-with-pf-0470) with this source.

```json
{"review":{"rating_cap":2,"labels":["legal","style"],"escalation":false}}
```

The first two links each point to a shared destination containing the selected JSON value. The third places the boolean `false` beneath its caller. The bare policy link stays a resource. Nothing in these values defines executable instructions.

| Authored reference | Required result |
| --- | --- |
| `[Labels](policy.json#/review/labels)` | Select the list when the file is declared. A file outside the declaration remains a resource. |
| `[! Cap](policy.json#/review/rating_cap)` | Require an eligible data selection even when the filename is misspelled or the preset is out of scope. |
| `[!↳ Escalation](policy.json#/review/escalation)` | Require the selected value and place a copy at each use. Preserve existing Markdown directives. |
| `[Policy](policy.json)` | Preserve the resource, including when the preset swaps data files. |
| `[Cap](policy.json#/review/typo)` | A declared source makes a missing effective key an error even without a mark. |

### Required references

Write one ASCII `!` (U+0021) first inside the link label. Follow it with any legal [operator sequence](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/operators.md#L20-L33), then a space and the label. The modifier requires the target to resolve and preserves the operation. A failed requirement stops publication at the referring link. Titles keep their preset meaning.

| Source | Required behaviour |
| --- | --- |
| `[! Cap](policy.json#/review/rating_cap)` | Require eligible data and reuse the same destination as the ordinary selection. |
| `[!↳ Cap](policy.json#/review/rating_cap)` | Place the value at the caller. Plain `↳` already requires a target. |
| `[! Rules](rules.md#checks)` | Require a declaring Markdown target and the specified section. |
| `[!↳ Rules](rules.md#checks)` | Compose the required Markdown section inline. |
| `[!→ Read](guide.md)` | Build the required separate bundle for the same agent. |
| `[!⇉ Review](review.md)` | Build the required child and preserve the published dispatch mark `⇉`. |
| `[!¬ Read](guide.md)` | Validate the deferred target now. Leave its contents for the later run. |
| `[!¬↳ Rules](rules.md#checks)` | Validate the deferred section and preserve the generated composition handoff. |

Parse the modifier separately from the operation. Apply the existing combination, eligibility, scope, title, deferral and publication rules to the remaining marks. Check the effective target after allowed substitution. A required data request must resolve to eligible data. An effective Markdown target must declare Prosiform. Deferral validates only what the underlying operator requires on this run. Fresh compilation establishes its own permissions.

Consume `!` when publishing. Keep every mark the underlying operation publishes. Recognise the same prefix in inline and reference-style links and wherever the existing operator reader handles labels. The exclamation in `![Icon](logo.png)` belongs to image syntax. A lone `!` or `!Cap` lacks the operator separator and stays text. Refuse duplicated, misplaced or separated marks such as `!! Cap`, `↳! Cap` and `! ↳ Cap`. Reject invalid combinations such as `!¬⇉` and retired marks. The modifier grants no new target kind. Data cannot be dispatched, deferred or opened as a standalone Markdown bundle. A Markdown child, copy or brief may itself contain data links.

## Scope and substitution

```yaml
prosiform:
  review:
    data:
      scope: run
      files: [policy.json, trial.json, exceptions.yaml]
    subst:
      scope: run
      pairs:
        - "policy.json": "trial.json"
        - "policy.json#/review/rating_cap": "exceptions.yaml#/cap"
```

A named entry preset makes these files available across the run. Without `scope: run`, the declaration belongs to its document. Each composed copy or brief applies its own selected presets. Each child combines its writer's declarations with captured entry permissions. A deferred Markdown compilation starts afresh. A preset import resolves its file list from the physical declaration, a link from the writing source, and a replacement from the key's directory. Compare canonical paths after resolution. A file declaration grants eligibility only. Avoid opening unused data files. Include scope in cached decisions, retain coalesced declaration origins and reject incompatible scopes in one effective preset.

1. Recognise the request using the selected declarations and the link's intent. For data pairs require eligibility of the original and effective sources. A declared placeholder need not exist if replaced. Preserve existing non-data substitutions outside this feature.
2. Follow [existing lookup order](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/substitution.md#L61-L95) once. Search the exact key before the file, using trial, entry and writer order within each. A file swap preserves the requested pointer. An exact pair supplies the replacement key. In the example, labels come from `trial.json#/review/labels` and the cap from `exceptions.yaml#/cap`. Reject redirects between data and Markdown, ambiguous mappings and missing effective targets. A data swap never redirects the bare resource.
3. Resolve each reference independently. Selecting a parent never patches its children. Within one bundle compare overlapping requested paths by decoded tokens, mapping inherited descendants back to the requested identity. If a direct child disagrees with a selected ancestor, including absence or a different type, fail and identify both sites. Allow agreement. Compare maps by key, lists in order and numbers exactly. Keep booleans distinct from numbers. Independent child bundles can use different policies.
4. Record the pair actually applied. An applied pair cannot also produce `W_SUBST_UNUSED`. Preserve the established treatment of untouched document and run pairs.

## Exact values and output

- Read local `.yaml` and `.json` through bounded, no-follow access. JSON Schema is JSON data. Use one capture per canonical source across imports, discovery and bundles. Validate every lexical walk. Count files, bytes, nesting, links, targets and emitted copies under the existing budgets.
- Follow the [fragment rules](https://github.com/m2ux/prosiform/blob/c2f8fd43feb127bea15c5bca653449a43e6cbae2/artifacts/planning/2026-12-19-structured-key-selection/feasibility.md#relative-links-and-fragment-meaning). Split the URI before strict UTF-8 percent decoding. Decode once, then split the pointer into tokens and unescape `~1` and `~0` once. Require a slash-led pointer. Match exact string keys, including empty names and numeric-looking keys. Traversal through a sequence or a scalar fails. A list selected as a value stays intact.
- Accept one unambiguous YAML document or strict JSON. Reject duplicate keys, non-string map keys, aliases, merges, foreign tags, non-finite numbers and unrepresentable values. Preserve lexically exact numeric value without a binary float round trip. Bound conversion work. A present null differs from a missing key. No expressions, schema validation, reference expansion, network access, TOML or runtime injection.
- Give a plain link one reusable target per effective source and decoded path per bundle. Retain provenance for every requested path even when destinations coincide. Inline placement uses the leaf key as destination title and its parent path or source filename as contribution title. Escape visible labels, give an empty key a readable label and allocate collision-free anchors. Identity never comes from a slug. Encode values as deterministic fenced JSON with protective delimiters. Reparse the candidate to check destination integrity, literal boundaries, exact coverage and absence of new links or instructions.
- Invalid selection stops publication. Identify the authored link, source coordinate, requested and effective paths when different, and the cause. Keep existing access and budget diagnostics. Test dry runs and preservation of previous output.

## Evidence and downstream work

Use the existing source digest table and a closed, versioned ledger shape for structured contributions. Keep schema 1 stable for ordinary builds. Identify the extended shape separately when structured selections occur. Each contribution links its writer, requested file and pointer, effective file and pointer, placement and substitution origin to the relevant bundle. Verify captures against original bytes. Do not invent Markdown source lines for a key. Verification can detect an edit elsewhere in a contributing file even if rendered bytes are identical.

Only the Prosiform compiler and its contract, corpus, examples and documentation change. Keep the source workflow and both skill repositories untouched during implementation. The [migration gate](https://github.com/m2ux/prosiform-skills/blob/engineering/artifacts/planning/2026-12-19-i17-workflow-migration/review.md#compiler-prerequisite) requires a verified build. At delivery, link the merged revision and passing evidence to P10 and the migration before confirming completion. A proposal status or a generated adapter is insufficient.
