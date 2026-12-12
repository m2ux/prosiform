# Scope and conflict matrix

An author can home any supported preset field in YAML, select all or partial matches in a grouped import, and compose a preset using imports declared in YAML. Bundling resolves compatible contributions and reports conflicting combinations using an appropriate diagnostic. The public documentation and tests cover the resulting contract.

## Authoring contract

Use the existing grouped `imports` form in each receiving Markdown or YAML preset. It takes one explicit local `.yaml` file under `from` and a nonempty list of selectors under `presets`. Exact names and wildcard selectors can contribute any supported preset field. A YAML preset can use the same form to compose further YAML presets.

This source specimen gives the Markdown preset `review` its capability level from YAML. It also takes the model map reached through the nested import.

**Markdown frontmatter**

```yaml
prosiform:
  review:
    imports:
      - from: presets/settings.yaml
        presets: ['review-*']
```

**`presets/settings.yaml`**

```yaml
review-role:
  level: judgement
  brief: '#given'
review-models:
  imports:
    - from: models.yaml
      presets: [dispatch-models]
```

The Markdown preset remains `review` in selection and listing. The brief targets its Markdown heading `#given`. The nested path resolves to `presets/models.yaml`. The model map contributes at the entry when the run puts that preset in force.

## Selection

- Compare complete preset names after trimming and case folding. `*` matches zero or more characters within a name. Quote patterns such as `'*'`, `'review-*'` and `'*strict*'` in YAML. Other punctuation is literal. Settings-file preset names reserve `*`, and `default` remains reserved for Markdown.
- Resolve selectors in list order and expand each pattern in YAML declaration order. Two declarations with the same normalized name in a selection are ambiguous. Two items in an entry that select the same declaration overlap. Diagnose these at the affected selector and include the other location or declarations.
- Keep `from` as one rooted, source-relative file reference. A wildcard hit follows the same access, capture and cycle rules as an exact hit. A same-file wildcard that selects the preset currently being resolved creates a cycle.

## Effective preset

- Flatten the receiving preset's inline fields and all reached YAML contributions before its roles are used. A YAML preset contributes fields and origins. The receiving Markdown preset owns the local name, choice group membership, layout membership, scope activation and brief target. Import paths and substitution keys remain relative to their declaring file. Substitution targets resolve from the key's directory.
- Compose disjoint fields and coalesce equal values. Compare `group` as name and depth and `choice` as normalized local group and choice line. Compare `stub`, `brief` and `level` as their decoded strings. Merge `levels` by level name and substitution pairs by resolved key and target identity. A declaration reached twice through a diamond has one origin. Origin order follows path and declaration location for conflicts.
- Treat an omitted `subst.scope` as absent while composing. An explicit scope participates in equality and conflict checks. Apply `document` when the effective preset has no explicit scope. A stub with effective pairs requires explicit `run`, which can arrive through an import. An authored stub with its own substitution mapping still requires explicit `run` in its effective preset. An imported empty pairs list with no scope is neutral.
- Validate field shape at the originating declaration and validate the effective roles against the receiving preset. Duplicate local choice names are checked after composition. The existing choice, default, scope, brief and entry-activation constraints apply to the resulting Markdown preset. Apply selected-over-default layering where the existing contract permits it, after each receiving preset is composed.
- Build, check mode and preset listing resolve the fields needed by role-sensitive consumers. Both first and repeated selections validate against the effective preset. Reuse captured YAML declarations and flattened contributions. Check Markdown name, ownership and off-entry activation in the receiving context.
- A plain deferral ordinarily leaves target imports unread. If a run name is a candidate for carriage and the matching local preset's stub status can depend on imports, resolve that preset's imports as metadata before publishing the title. Use its effective stub status to decide carriage. Follow the normal import access, diagnostic and capture rules for that read. Cover the deferred title, the follow-on run and a no-collision case where the YAML remains unread.
- Choice-aware deferrals resolve YAML role metadata before classifying requested choices. The ledger and verification retain each settings source actually read. Listing charges each distinct YAML source it reads against the aggregate input budget, with the Markdown head remaining a declaration-only read. A listing over budget fails before writing JSON.

## Refusals

Check intrinsic declaration shape while decoding. Resolve import targets and selectors before combining their values for each receiving preset. Report incompatible contributions before receiver-specific restrictions. A `default` importing both a choice and a stub thus reports the two-source conflict. A `default` importing either role alone reports the receiving-role restriction.

| Combination | Outcome | Fixture |
| --- | --- | --- |
| Unequal values for one field, model key or substitution key in one effective preset | `E_INVALID_USAGE`, exit 2. Identify both physical declarations. | Direct, nested, wildcard and inline-plus-import conflicts |
| Individually valid contributions form incompatible roles | `E_INVALID_USAGE`, exit 2. Identify both physical declarations. | A choice and a stub from separate sources, or a stub and an explicit `document` scope from separate sources |
| A malformed declaration, an incompatible role pair authored in one declaration, or a restriction of the receiving preset | `E_INVALID_CONVERSION_METADATA`, exit 1. Point to the field or receiving declaration. Include its origin when it is in another file. | Malformed field, same-declaration choice and stub, YAML choice or stub under local `default`, or missing explicit run scope for a stub with effective pairs |
| Missing file or name, or a wildcard with no matches | `E_TARGET_NOT_FOUND` at the missing file entry or preset selector. | Missing path, name and wildcard cases |
| Ambiguous normalized target names or an overlap in the entry | `E_INVALID_CONVERSION_METADATA` with the relevant declarations or selector locations. | Normalized name collision and exact/wildcard overlap |
| An active import path returns to one of its presets | `E_IMPORT_CYCLE` with the chain and import locations. | Same-file wildcard and cross-file nested cycle |

An invalid combination publishes no partial output and preserves an existing bundle set. Check overlapping refusals and assert code, exit and both locations in build and check mode. Build and check mode agree on the diagnostic class. Existing activation diagnostics still apply when a valid effective role is selected in an invalid context.

## Expansion and inspection

E00 keeps the existing import eligibility checks in force for wildcard selections. Its broad-match and diamond controls count concrete resolutions and settings captures in build and listing. Use a generated catalog of 1,024 named declarations and an equivalent exact list. Each concrete identity is flattened at most once per traversal and each settings source is captured once. Nested wildcard repeats exercise the traversal cache and observable budget crossings. Matching must avoid regex backtracking across wildcard segments. The fixture size is a test workload.

`pf --explain-preset DOC PRESET` resolves one explicitly declared local preset. It prints one bounded JSON object with the document and receiving preset name, grouped selector matches in traversal order, and effective fields with their physical declaration origins. `PRESET` is the complete local name under the normal name rules. The command explains the preset after import composition and before any run's default layering or role activation. It reads frontmatter and required YAML, uses listing's input and output limits, and fails with the same diagnostics as the resolver. The command writes its response to standard output. The ordinary `--presets` response retains its current shape.

## Documentation style

Keep Prosiform's existing authoring and running page sequence. Lead with a runnable example, place edge cases under their existing topics, keep error codes and remedies in refusal tables, and link each rule to its owner. Keep prose short and readable at the current sentence and paragraph limits. Use a compact diagram for a flow or decision, with a plain caption and one purpose per figure. Run `make prose reachability` and review the changed pages alongside the existing guide and executable examples. [Prosiform documentation style](https://github.com/m2ux/prosiform/blob/9daaccdabb99b7c8d488d5a1657b08efdf517625/AGENTS.md#documentation)

The diagnostic split follows [current metadata and import refusals](https://github.com/m2ux/prosiform/blob/9daaccdabb99b7c8d488d5a1657b08efdf517625/docs/design.md#metadata-failures). Source and CLI findings are in the [feasibility investigation](https://github.com/m2ux/prosiform/blob/ae53decaf2ed12c3b472e518cd564d9b787ab87c/artifacts/planning/2026-12-12-yaml-preset-composition/README.md).
