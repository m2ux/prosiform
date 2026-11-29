# Scoped Substitution Design

Status: user-requested planning; source syntax is proposed until specimen scrutiny and implementation. The reviewed epic map is published under the user's I20 delivery authorization.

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

A flow references a profile field:

```markdown
[board number](../profiles/current.md#board-number)
```

Existing whole-document substitution preserves the fragment and normal dependency selection carries the referenced section. Fixture and production are synthetic author-defined choices; pf understands neither application settings nor harness providers.

## Contract To Scrutinise

- subst is a mapping with pairs and optional scope. Scope is document when omitted for an ordinary or choice preset. Pairs is an ordered list of the existing single-key reference mappings; an empty list remains valid and supplies no mapping. Unknown keys, duplicate keys, invalid scope types or values and the list-shaped subst form are refused.
- A named selected compilation-entry preset may declare scope run. Default cannot declare run scope. Ordinary and choice roles can hold it; a choice and stub remain distinct roles.
- A trial stub holding pairs states scope run explicitly. A document-scoped stub mapping is invalid. The trial role permits inactive declarations in included sources. Explicit off-entry selection retains E_STUB_OFF_ENTRY; the guard is checked on cached sources too. Entry activation, reports and deferred-name behavior retain their existing rules.
- Included sources may declare inactive run-scoped ordinary/choice presets and trial stubs. Explicit off-entry activation fails, even on a cached reference. An entry tag activates no equally named nested preset.
- Trial wrappers own their mapping at their entry. An included workflow consumes that mapping without activating its own run-scoped profile preset. Relevance checks account for mappings already fixed by the entry.
- Resolve keys from the declaring source and substitutes by the existing key-relative rule. Preserve input fragments when the mapped value supplies none. Preserve fragment-only ownership and literal field values.
- Match exact document/fragment keys before whole-document keys. At the same key, precedence is trial stub, entry run configuration, writer-local pairs. Selected-over-default local layering retains its current meaning. Equal contributions may coalesce; incompatible contributions within a layer fail with the declaration origins.
- Resolve and freeze the entry map once, before dependency traversal. Reuse it for ordinary inclusion, immediate composition, dispatch briefs and transitive child bundles. Bundle selection and publication retain the selected entry profile identity and existing atomic output boundary.
- Deferred setting references publish concrete selected paths and fragments. A deferred flow is a new compilation: no automatic map inheritance, generated context file or ambient session lookup is introduced.
- Entry configuration uses ordinary routing diagnostics. Trial substitution reporting stays specific to trial stubs. Unused run pairs are reported once across the bundle set.
- No new library, profile-value parser, Contract parameter propagation, file copying or generic inherited-preset system is needed.

## Required Scrutiny

The design owner compares generated specimens with this proposal before admitting contract clauses. A source/result disagreement blocks implementation until resolved or replanned. The implementation reuses Substitution.redirect, entry map capture and dispatched_set; it does not assume that changing metadata parsing alone changes reach.

## Later Integrations

The ledger records declared/effective scope and lexical origins from captured build facts. Its schema is reconciled before admission while the delivered ledger-contract evidence stays frozen. Pure imports supply pairs; the receiver owns scope. An imported mapping cannot widen the receiving scope or activate a run mapping off-entry.

## Release Boundary

This is a breaking metadata shape. All maintained positive sources, tests, documentation and examples in the public source tree use subst.pairs when admitted. Historical engineering snapshots stay frozen; negative fixtures may retain the refused list shape. The release notes identify the shape change. No compatibility parser or runtime conversion path is planned.

The key profiles/current.md establishes profiles/ as the replacement directory. Its replacement is fixture.md, not profiles/fixture.md.
