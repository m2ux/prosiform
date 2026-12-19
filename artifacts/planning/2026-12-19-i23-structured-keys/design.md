# Structured selection contract

## Author surface

The [approved proposal](https://github.com/m2ux/prosiform/blob/6a3b8bfb4a12eaae14654ec05bf2b72d723daff6/artifacts/planning/2026-12-19-structured-key-selection/proposal.md) covers build-time data only. Use the [review specimen](evidence.md#observed-with-pf-0470) with this source.

```json
{"review":{"rating_cap":2,"labels":["legal","style"],"escalation":false}}
```

The first two links each point to a shared destination containing the selected JSON value. The third places the boolean `false` beneath its caller. The bare policy link stays a resource. Nothing in these values defines executable instructions.

### Link resolution

Check references in selected content during both `pf -c` and ordinary builds. Parse the written identity without probing the target. Settle the applicable entry choices, imports and writer or copy presets, then apply one winning substitution. Only the effective target must exist. An absent file, a missing heading and a missing data key are all valid placeholders. A pending choice keeps its normal choice response. A provisional discovery pass cannot reject a placeholder or cache a miss before the governing presets are known. Use the same effective target for discovery, rendering, verification and diagnostics. Never fetch a remote reference.

| Ordinary link or directive | Outcome |
| --- | --- |
| `[Rules](rules.md)` | Fail if the effective local Markdown file is missing. Preserve an ordinary link to an existing file without a Prosiform declaration. |
| `[Checks](rules.md#checks)` | For a declaring document, require an eligible unambiguous section. Leave a non-declaring document’s fragment untouched. |
| `[Cap](policy.json#/review/rating_cap)` | Require an eligible source and the exact key. A misspelled file, unknown key, malformed pointer or out-of-scope source fails. |
| `[↳ Escalation](policy.json#/review/escalation)` | Require the same resolution and place a copy at each caller. |
| `[Policy](policy.json)` | Keep a bare data file as a resource, even when a data swap applies to its keys. |
| `[Guide](https://example.org/guide.md)`, `![Icon](logo.png)` | Preserve remote links and images. Keep existing warnings for resources. |

Local Markdown means the profile’s `.md` and `.markdown` destinations, including ordinary reference definitions and selected diagram links. Resolve fragment-only links against the writing document. Use the existing path and access rules, including lexical directory walks. Validate the effective walk for every occurrence before reusing a canonical capture. A missing path component remains an error even when normalisation would produce an existing file. Distinguish a missing file from a file that declares nothing.

For local `.yaml` and `.json` destinations, a fragment beginning with `/` after one URI decode requests compilation. `#%2Fcap` and `#/cap` select the same key. `#/%7E1` names the key `/`. Bare paths, empty fragments and named anchors remain resources. Reject malformed escapes in a pointer. Check eligibility independently of whether the path matches a declared file. A typo must never turn a pointer into a resource. Leave ordinary non-pointer resources as text. Apply these checks only to selected uses. An unused definition, an unused declaration or an unselected section cannot fail merely because it mentions an absent target.

Keep the current [operator grammar](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/operators.md#L20-L33). Punctuation in a label carries no new meaning. Preserve existing marked-target restrictions, handoffs and deferral checks. A data value cannot itself be dispatched, deferred or opened as a standalone Markdown bundle. A Markdown child, copy or brief can contain data links.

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

A named entry preset makes these files available across the run. Without `scope: run`, the declaration belongs to its document. Each composed copy or brief applies its own selected presets. Each child combines its writer's declarations with captured entry permissions. A deferred Markdown compilation starts afresh. A preset import resolves its file list from the physical declaration, a link from the writing source, and a replacement from the key's directory. Compare canonical paths after resolution. A file declaration grants eligibility only. Avoid opening unused data files. Include scope in cached decisions. Within one receiving preset union the file lists in declaration order. Coalesce repeated canonical paths across imports and retain every origin. Apply the document default to each data declaration before combining. Reject different scopes within that preset so importing a document-local file cannot widen its permission. Keep separate selected presets independent. Charge each imported origin and provenance link to `import-steps`.

1. Recognise pointer syntax independently of the file list. For data pairs require eligibility of the original and effective sources. A declaration authorises the requested name without requiring a physical file or key. Resolve access, existence and pointer traversal only on the winning destination. Never fall back to the original or a lower-priority swap if the winning destination fails. Preserve existing non-data substitutions outside this feature.
2. Follow [existing lookup order](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/substitution.md#L61-L95) once. Search the exact key before the file, using trial, entry and writer order within each. A file swap maps file to file and preserves the requested pointer. Reject a file-wide mapping to a single key. An exact pair may specify a replacement pointer or inherit the requested pointer when the replacement omits it. Compare decoded tokens for exact matches. In the example, labels come from `trial.json#/review/labels` and the cap from `exceptions.yaml#/cap`. Reject redirects between data and Markdown, ambiguous mappings and missing effective targets. A data swap never redirects the bare resource.
3. Resolve each reference independently. Selecting a parent never patches its children. Within one bundle compare overlapping requested paths by decoded tokens, mapping inherited descendants back to the requested identity. If a direct child disagrees with a selected ancestor, including absence or a different type, fail and identify both sites. Allow agreement. Compare maps by key, lists in order and numbers exactly. Keep booleans distinct from numbers. Independent child bundles can use different policies.
4. Record the pair actually applied. An applied pair cannot also produce `W_SUBST_UNUSED`. Preserve the established treatment of untouched document and run pairs.

## Exact values and output

- Read local `.yaml` and `.json` through bounded, no-follow access. JSON Schema is JSON data. Use one capture per canonical source across imports, discovery and bundles. Validate every lexical walk. Count files, bytes, nesting, links, targets and emitted copies under the existing budgets.
- Follow the [fragment rules](https://github.com/m2ux/prosiform/blob/6a3b8bfb4a12eaae14654ec05bf2b72d723daff6/artifacts/planning/2026-12-19-structured-key-selection/feasibility.md#relative-links-and-fragment-meaning). Split the URI before strict UTF-8 percent decoding. Decode once, then split the pointer into tokens and unescape `~1` and `~0` once. Require a slash-led pointer. Match exact string keys, including empty names and numeric-looking keys. Traversal through a sequence or a scalar fails. A list selected as a value stays intact.
- Accept one unambiguous YAML document or strict JSON. Reject duplicate keys, non-string map keys, aliases, merges, foreign tags, non-finite numbers and unrepresentable values. Preserve lexically exact numeric value without a binary float round trip. Bound conversion work. A present null differs from a missing key. No expressions, schema validation, reference expansion, network access, TOML or runtime injection.
- Give a plain link one reusable target per effective source and decoded path per bundle. Retain provenance for every requested path even when destinations coincide. Inline placement uses the leaf key as destination title and its parent path or source filename as contribution title. Escape visible labels, give an empty key a readable label and allocate collision-free anchors. Identity never comes from a slug. Encode values as deterministic fenced JSON with protective delimiters. Reparse the candidate to check destination integrity, literal boundaries, exact coverage and absence of new links or instructions.
- Invalid selection stops publication. Identify the authored link, source coordinate, requested and effective paths when different, and the cause. Keep existing access and budget diagnostics. Test dry runs and preservation of previous output.

## Evidence and downstream work

Use the existing source digest table and a closed, versioned ledger shape for structured contributions. Use schema 1 for a run without structured contributions. Use schema 2 for the entire run when any bundle, including a child alone, contains one. Require at least one structured contribution in schema 2. Reject mixed shapes and unknown versions. Each contribution links its writer, requested file and pointer, effective file and pointer, placement and substitution origin to the relevant bundle. Give each captured file one digest. Mark a file supplying selected data as content even when it also supplies settings. A replaced placeholder is a request identity and needs no digest unless independently captured. Require each effective source and writer to appear in the source table. Verify captures against original bytes. Do not invent Markdown source lines for a key. Verification can detect an edit elsewhere in a contributing file even if rendered bytes are identical.

Only the Prosiform compiler and its contract, corpus, examples and documentation change. Keep the source workflow and both skill repositories untouched during implementation. The [migration gate](https://github.com/m2ux/prosiform-skills/blob/engineering/artifacts/planning/2026-12-19-i17-workflow-migration/review.md#compiler-prerequisite) requires a verified build. At delivery, link the merged revision and passing evidence to P10 and the migration before confirming completion. A proposal status or a generated adapter is insufficient. Record the [authoring runner constraint](replay.md#handoff) separately.
