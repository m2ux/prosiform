# Scope and conflict matrix

An author can home any supported preset field in YAML, select all or partial matches in a grouped import, and compose a preset using imports declared in YAML. Bundling resolves compatible contributions and reports conflicting combinations using an appropriate diagnostic. The public documentation and tests cover the resulting contract.

## Documentation style

Keep Prosiform's existing authoring and running page sequence. Lead with a runnable example, place edge cases under their existing topics, keep error codes and remedies in refusal tables, and link each rule to its owner. Keep prose short and readable at the current sentence and paragraph limits. Use a compact diagram for a flow or decision, with a plain caption and one purpose per figure. Run `make prose reachability` and review the changed pages alongside the existing guide and executable examples. [Prosiform documentation style](https://github.com/m2ux/prosiform/blob/9daaccdabb99b7c8d488d5a1657b08efdf517625/AGENTS.md#documentation)

## Proposed resolution

Use the existing grouped `from` and `presets` form for exact and wildcard names. The proposed match is case-insensitive after trimming, with `*` matching zero or more characters. A pattern expands in YAML declaration order at its position in the authored list. Quote patterns in YAML. Keep one resolved file per entry and use existing rooted source access. Existing nested imports work in 0.46.0. The new example makes them visible and tests wildcard selection across the same traversal.

For YAML-hosted roles, the draft favors fields contributing through the grouped import, with an explicit receiving Markdown preset as their owner. The receiving preset's name, body, selection and normal default layering govern the result. A brief fragment names the receiving Markdown document. Imports and substitution keys keep their declaring-file paths. Resolve the authoring-form decision at the start of the roles epic using accepted and refused source specimens.

| Combination | Proposed outcome | Test |
| --- | --- | --- |
| Disjoint fields, model keys or substitution identities | Combine in the receiving preset. A defined field value fills an absent field. | Inline-equivalence bundle and listing |
| Equal values from distinct declarations | Coalesce. Keep each declaring origin and retain an origin reached through a diamond once. Compare group name and depth together, choice group and description together, and substitutions by resolved identity. | Direct, nested and wildcard provenance controls |
| Different values for one field or key | `E_INVALID_USAGE`, exit 2, with the deterministic primary declaration and the other as related. Apply the established selected-over-default layering where it is valid. | Level, model map, substitutions, layout group, choice, stub, brief and explicit scope conflict fixtures |
| Individually legal fields form incompatible roles | `E_INVALID_USAGE`, exit 2, with both declarations. For example, contributions that make a single preset both a choice and a stub conflict. | Cross-source role combinations and no-publication controls |
| Malformed field or a role forbidden in the receiving declaration | `E_INVALID_CONVERSION_METADATA`, exit 1, at the offending declaration and with the receiving site when it explains the refusal. Examples include an invalid brief shape and a choice under local `default`. | Inline and YAML negative metadata controls |
| Missing file or name, empty wildcard result | `E_TARGET_NOT_FOUND`, at the file entry or name selector as applicable. | Missing path, name and wildcard cases |
| Ambiguity or overlap within one grouped selection | `E_INVALID_CONVERSION_METADATA`, with the matched conflicting declarations or both selectors. | Case collision and exact/wildcard overlap |
| A preset recurs on an active import path | `E_IMPORT_CYCLE`, with the chain and actual import locations. | Same-file and cross-file nested wildcard cases |

The implementation must differentiate an explicitly authored substitution scope from an absent one, apply the documented entry-only run scope rules, and preserve the existing no-partial-publication guarantee. Invalid input and incompatible valid contributions use the same error classification in check and build mode. Preset listing exercises the same resolved metadata within its normal reach. The full corpus and published example accompany behavior changes, and the prior contract corpus is compared before choosing release version.

The diagnostic split follows [current metadata and import refusals](https://github.com/m2ux/prosiform/blob/9daaccdabb99b7c8d488d5a1657b08efdf517625/docs/design.md#metadata-failures). Source and CLI findings are in the [feasibility investigation](https://github.com/m2ux/prosiform/blob/ae53decaf2ed12c3b472e518cd564d9b787ab87c/artifacts/planning/2026-12-12-yaml-preset-composition/README.md).
