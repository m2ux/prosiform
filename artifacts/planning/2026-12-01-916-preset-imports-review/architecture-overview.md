# Architecture Overview — Preset Imports

> architecture-overview · [m2ux/prosiform#916](https://github.com/m2ux/prosiform/pull/916) · 2026-12-01

## Summary

A preset may now name other documents' presets under `imports`, and their `levels` and `subst` pairs flatten into it before any rule reads the preset. The change adds one module, `imports`, which the command line (`cli`) calls from the bundling traversal and from the preset listing; the ledger and the warnings read the flattened result. Authors write a level map or a substitution pair once and reuse it across sources, with each imported setting traced to the document declaring it.

## Structure

The run's traversal reads each source, then asks `imports.Resolver` to flatten every preset holding imports. The resolver reads each **target** (the document an import entry names) whole through rooted no-follow access, capturing it as the run captures every source, picks the one **pure** preset the entry names (one stating only `levels`, `imports` and `subst` pairs), and walks nested imports depth first. Pair resolution in `closure` and the frontmatter decoder in `metadata` serve imported settings as they serve a document's own. The preset listing builds its own resolver that reads targets by frontmatter alone. Each flattened setting carries its **origins**, the declaring document and preset plus the presets importing it, which the ledger writes out.

```mermaid
---
title: Components — Preset Imports
---
flowchart LR
    Operator([Operator])

    subgraph CLI [cli]
        Traverse[traverse / flattened]
        List[list_presets]
        Pairs[imported_pairs / importing]
        Unused[unused_presets]
    end

    subgraph Imports [imports]
        Resolver[Resolver: flatten / preset / target]
        Readers[read / read_frontmatter / declared]
        Combine[combined / merged]
    end

    Metadata[metadata: Preset, Import, Origin]
    Closure[closure: subst_identity, subst_reference]
    Source[source: capture_of]
    Access[access: read_source, read_head]
    Ledger[ledger: originated / importing]
    Listing[listing: details]

    Operator -->|pf entry.md| Traverse
    Operator -->|pf --presets| List
    Traverse -->|seed, flatten| Resolver
    List -->|flatten with read_frontmatter| Resolver
    Resolver -->|check each named preset| Pairs
    Resolver -->|read target| Readers
    Readers -->|bytes| Access
    Readers -->|decode presets| Metadata
    Readers -->|capture| Source
    Resolver -->|flatten frame| Combine
    Combine -->|pair identity| Closure
    Traverse -->|flattened presets| Unused
    Traverse -->|origins| Ledger
    List -->|flattened presets| Listing

    style Resolver fill:#c8e6c9,stroke:#2e7d32
    style Readers fill:#c8e6c9,stroke:#2e7d32
    style Combine fill:#c8e6c9,stroke:#2e7d32
    style Traverse fill:#fff9c4,stroke:#f9a825
    style List fill:#fff9c4,stroke:#f9a825
    style Pairs fill:#c8e6c9,stroke:#2e7d32
    style Unused fill:#fff9c4,stroke:#f9a825
    style Metadata fill:#fff9c4,stroke:#f9a825
    style Ledger fill:#fff9c4,stroke:#f9a825
    style Listing fill:#fff9c4,stroke:#f9a825
    style Closure fill:#fff9c4,stroke:#f9a825
    style Source fill:#fff9c4,stroke:#f9a825
    style Access fill:#f5f5f5,stroke:#9e9e9e
```

Green is new, yellow altered, grey untouched.

### imports

- **`Resolver`.**
  One traversal's imports: each target read once (`targets`), each preset identity flattened once (`flattened`), and the bytes read for presets alone (`sizes`). `reader` is `read` for a run and `read_frontmatter` for a listing; `check` is the caller's pair validator.
- **`read`, `read_frontmatter`, `declared`.**
  `read` reads a whole target within `file-bytes` and `input-bytes`; `read_frontmatter` reads its head alone through `access.read_head`, within `file-bytes`. Both decode the frontmatter with `declared` and return a `Target` with its `Capture`.
- **`selected`, `pure`, `chosen`.**
  Match the entry's preset name against `Preset.selector` and refuse a target preset stating a receiver's role (`group`, `choice`, `stub`, `brief`, `level`, `subst` scope).
- **`combined`, `merged`, `conflict`, `cycle`.**
  Fold a preset's own settings with its resolved imports, prefixing each imported origin with the receiver; coalesce equal values, refuse unequal ones with `E_INVALID_USAGE` and a returning chain with `E_IMPORT_CYCLE`.

### cli

- **`traverse.flattened`.**
  Seeds the resolver with each document read as content, flattens its presets, and adds every target's capture to the run's captures rechecked before publication.
- **`imported_pairs`, `importing`.**
  `imported_pairs` holds an imported preset's pairs to the rules a document's own meet, raising each refusal as an import refusal naming the target; `importing` reports it along the importing document's chain with exit 2 for usage rules and 1 otherwise.
- **`list_presets`.**
  Flattens the listed document's presets with a frontmatter-only resolver before `listing` renders them.
- **`unused_presets`.**
  Credits every preset any read source imports, run-wide, before raising `W_PRESET_UNUSED`.

### Declarations and records

- **`metadata`.**
  Adds `Import` (`path`, `preset`, `location`), `Origin` (declaring preset and location, importing presets), `Preset.imports`, `Preset.imported`, `Preset.level_origins` and the declaration coordinates `Preset.selector` names a preset by.
- **`closure`, `source`.**
  `subst_identity` and `subst_reference` resolve a pair from its declaring document; `source.capture_of` builds the capture shared by `cli.read_document` and the readers.
- **`ledger`, `listing`.**
  `originated` closes a level or substitution row with `imports` and `also`; `listing.details` prints each `import` line and the origin of each setting held through it.

## Behaviour

Two flows run imports: bundling a run and listing a document's presets.

### Flattening During a Run

A source read by the traversal yields its presets with every import flattened, or a refusal located at the import entry.

```mermaid
---
title: Sequence — Flattening During a Run
---
sequenceDiagram
    participant Traverse as cli.traverse.flattened
    participant Resolver as imports.Resolver
    participant Read as imports.read
    participant Pairs as cli.imported_pairs
    participant Combine as imports.combined

    Traverse->>Resolver: seed(document, presets, capture)
    Traverse->>Resolver: flatten(document, conversion, known, total, chain)
    loop each preset holding imports, depth first
        Resolver->>Resolver: preset → target(entry)
        Resolver->>Read: read target within budgets
        Read-->>Resolver: Target(presets, capture, size)
        Resolver->>Pairs: check(found, named preset)
        Resolver->>Resolver: cycle check on the walked chain
        Resolver->>Combine: combined(frame)
        Combine-->>Resolver: flattened preset with origins
    end
    Resolver-->>Traverse: conversion with flattened presets
    Traverse->>Traverse: capturing(each target's capture)
```

- **Seed.**
  A document already read as content is recorded as a target, so importing its own presets reads it no second time and its bytes count once.
- **Target.**
  `files` is held for each new target; a held target reached by another walk path is rechecked with `walked`.
- **Check.**
  Each named preset is validated once per target and selector; a refusal surfaces through `importing` with the importer's chain.
- **Combine.**
  Equal values coalesce with every origin; a conflict names the first declaration in path order.

### Listing Presets

`pf --presets doc.md` prints each preset of one document with its imports and origins, writing nothing.

```mermaid
---
title: Sequence — Listing Presets
---
sequenceDiagram
    actor Operator
    participant List as cli.list_presets
    participant Resolver as imports.Resolver
    participant Head as imports.read_frontmatter
    participant Render as listing.render

    Operator->>List: pf --presets doc.md
    List->>List: read_declaration(doc.md)
    List->>Resolver: flatten(doc.md, settings, …)
    Resolver->>Head: read target head within file-bytes
    Head-->>Resolver: Target(presets, capture, 0)
    Resolver-->>List: flattened settings
    List->>Render: preset_listing(settings)
    Render-->>Operator: preset lines, import lines, origins
```

- **Head only.**
  A target's body is never read by the listing, so its size and encoding refuse nothing; `input-bytes` is not consumed.

## What Changed

### imports

- **New module.**
  Captures, validates and flattens imported presets with one resolver per traversal or listing.

### cli

- **Traversal and listing.**
  Both flatten presets through the resolver; refusals carry the importer's chain; unused-preset warnings credit imports run-wide.

### metadata, closure, source

- **Declarations.**
  Presets carry imports, origins and declaration coordinates; pair resolution and capture records are shared with the import readers.

### ledger, listing

- **Origins.**
  Rows and listing lines name each imported setting's declaring document, preset and importers.

## Reading Order

1. **[src/prosiform/metadata.py](https://github.com/m2ux/prosiform/blob/12cfbedee18764106766014566fb7d750422f2f4/src/prosiform/metadata.py#L102-L232)** — `Origin`, `Preset` and `Import`, the shapes every later file passes around.
2. **[src/prosiform/imports.py](https://github.com/m2ux/prosiform/blob/12cfbedee18764106766014566fb7d750422f2f4/src/prosiform/imports.py#L489-L630)** — `Resolver`, the single place imports flatten.
3. **[src/prosiform/imports.py](https://github.com/m2ux/prosiform/blob/12cfbedee18764106766014566fb7d750422f2f4/src/prosiform/imports.py#L225-L447)** — the two readers, the decoder and the name and purity checks the resolver calls.
4. **[src/prosiform/imports.py](https://github.com/m2ux/prosiform/blob/12cfbedee18764106766014566fb7d750422f2f4/src/prosiform/imports.py#L650-L818)** — `combined`, `merged` and the conflict and cycle refusals.
5. **[src/prosiform/cli.py](https://github.com/m2ux/prosiform/blob/12cfbedee18764106766014566fb7d750422f2f4/src/prosiform/cli.py#L3305-L3337)** — the traversal's resolver and `flattened`.
6. **[src/prosiform/cli.py](https://github.com/m2ux/prosiform/blob/12cfbedee18764106766014566fb7d750422f2f4/src/prosiform/cli.py#L1684-L1880)** — `importing`, `imported_pairs` and `list_presets`.
7. **[src/prosiform/cli.py](https://github.com/m2ux/prosiform/blob/12cfbedee18764106766014566fb7d750422f2f4/src/prosiform/cli.py#L5504-L5540)** — `unused_presets` and its run-wide import credit.
8. **[src/prosiform/ledger.py](https://github.com/m2ux/prosiform/blob/12cfbedee18764106766014566fb7d750422f2f4/src/prosiform/ledger.py#L415-L448)** — how origins become ledger rows.
9. **[example/preset-imports/README.md](https://github.com/m2ux/prosiform/blob/12cfbedee18764106766014566fb7d750422f2f4/example/preset-imports/README.md)** — the public example and its inline control.

## Risks and Watch Points

- **Two readers, two budgets.**
  A run counts a target whole toward `file-bytes` and `input-bytes`; a listing reads its head alone. A target whose body breaks a budget or its encoding lists but refuses in a run, by design ([listing fixture](https://github.com/m2ux/prosiform/blob/12cfbedee18764106766014566fb7d750422f2f4/fixtures/listing/a-listing-reads-import-targets-by-frontmatter/manifest.toml)).
- **Identity is the canonical path.**
  Cycle and once-only checks key on the normalized path and selector, so a hard-linked copy is a separate identity.
- **Every preset of a read source flattens.**
  A preset not in force is still flattened, so its missing import refuses the run.

## References

- **R1.** [Review pull request](https://github.com/m2ux/prosiform/pull/916) — the Changes listing and task merges.
- **R2.** [Design, Preset imports](https://github.com/m2ux/prosiform/blob/aaf5317a5014739da27617ee4e9775f9bcba3a16/artifacts/planning/2026-10-17-prosiform-v1/design.md#preset-imports) — the clauses the change implements.
- **R3.** [Agent review](agent-review.json) — the integration review and its fix-only re-review.
