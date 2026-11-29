# Scoped Substitution Design

Status: syntax and entry boundary scrutinised for E02 implementation. [Scrutiny](scrutiny.md) separates accepted-source controls, bounded candidate observations and product acceptance. W03 owns admission to the governing compiler contract after implementation checks.

## Source Shape

```yaml
prosiform:
  fixture:
    choice: {group: profile, states: Uses fixture configuration}
    subst:
      scope: run
      pairs:
        - profiles/current.md: fixture.md
```

The canonical subst value is a mapping containing required pairs and optional scope. Pairs is an ordered list of existing single-key reference mappings; an empty list supplies no mapping. Scope is document when omitted. Unknown or duplicate keys, malformed pairs, wrong types, invalid scope values and list-shaped subst values are refused.

## Declaration And Activation

- Ordinary and choice presets default to document scope. A selected named compilation-entry preset may explicitly declare run scope. Default cannot establish run scope.
- An included source may declare inactive run-scoped ordinary/choice presets and trial stubs. An entry tag activates no equally named nested preset. Explicit off-entry activation is refused at its reference and declaration, including when the source is cached. Explicit stub selection retains E_STUB_OFF_ENTRY.
- A trial stub declaring substitution pairs states scope run explicitly. A document-scoped or scope-omitted stub mapping is invalid. Choice and stub remain distinct roles; a stub without substitution settings retains its established role.
- A selected named run profile supplies build configuration even when no selected link consumes its pairs. Entry run configuration needs no actual-use discovery across child bundles; genuinely unused pairs warn once across the bundle set. Writer-local choice relevance retains its selected-content rules.
- A trial wrapper owns its entry map. An included workflow consumes that map without activating its own run preset. Run-profile choices remain relevant when only a child consumes their setting links. Entry activation, choice/brief independence and deferred-name rules retain their established owners.

## Lexical Paths And Fields

Keys name a document with an optional fragment, resolved from the declaring source. A fragment-only key is refused by the existing key-validation rule. Substitutes resolve relative to the key document's directory; a fragment-only substitute names a section of that key document.

For a declaration in entry.md, profiles/current.md maps to fixture.md as profiles/fixture.md. No logical current.md file is needed when an effective mapping resolves it before opening. A mapped value's explicit fragment wins; otherwise the input fragment stays. Normal dependency selection carries only the referenced section. Field values remain literal authored text.

## Precedence

Lookup considers the exact document/fragment key before its whole-document key. At each key, precedence is entry trial stub, entry run configuration, then writer-local pairs. A writer's exact-section key therefore wins over an entry's whole-document key. Within writer-local scope, selected presets layer over default at the same key.

Equal same-layer contributions may coalesce while remaining attributable to their declarations. Incompatible same-layer contributions refuse with both declaration origins. Layers remain distinct so cross-layer priority is independent of same-layer conflict detection.

## Capture And Reach

Entry selection resolves before the effective run map is frozen. The map is fixed once for construction of the bundle set and reused for ordinary inclusion, immediate composition, dispatch briefs and transitive child bundles. Discovery needed to validate an entry choice does not supply a second ambient map. Bundle selection retains the selected entry profile identity.

The implementation reuses the captured-map seam, Substitution.redirect and dispatched_set. Parsing a new metadata shape alone supplies no run reach, cached activation guard or production layer accounting.

## Deferred Compilations

A deferred setting link publishes its concrete selected path and fragment. A deferred workflow is a new compilation and establishes its own configuration. Preset names convey no automatic map inheritance; there is no generated configuration file or ambient session lookup.

## Diagnostics And Publication

Entry configuration uses ordinary routing diagnostics. Trial substitution reporting belongs to trial stubs. Genuine unused run pairs are reported once across the bundle set. Diagnostic and provenance records distinguish trial, entry configuration and writer-local declarations. Check mode, collisions and refusals preserve the existing atomic publication boundary.

## Implementation Boundary

The [acceptance matrix](matrix.md) names observed controls, candidate limits and remaining product checks. A source/result disagreement requires an explicit interpretation or smaller replan before governing-contract admission. The isolated candidate demonstrates transport feasibility; it establishes no production implementation or native acceptance.

No new dependency, profile-value parser, Contract parameter propagation, file copying or generic inherited-preset system is required. At the first sixty-minute fit checkpoint, broad traversal or architecture work returns a smaller plan.

## Later Integrations

The ledger records declared/effective scope and lexical origins from captured build facts. Its schema is reconciled before admission while delivered ledger-contract evidence stays frozen. Pure imports supply pairs; the receiver owns scope. An imported mapping cannot widen scope or activate a run map off-entry.

## Release Boundary

This is a breaking metadata shape. Maintained positive sources, tests, documentation and examples in the public source tree use subst.pairs. Historical engineering snapshots retain their bytes; negative fixtures may retain the refused list shape. Release notes identify the shape change. The metadata parser has one canonical form.
