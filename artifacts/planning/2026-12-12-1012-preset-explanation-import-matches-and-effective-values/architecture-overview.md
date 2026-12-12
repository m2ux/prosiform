# Architecture Overview — Preset Explanation

> architecture-overview · [m2ux/prosiform#1012](https://github.com/m2ux/prosiform/pull/1012) · 2026-12-12

## Summary

An author can inspect a single Markdown preset before default settings or bundle activation apply. The JSON response shows which names each YAML selector matched and which declarations supplied each value.

## Structure

The CLI requests one key from the frontmatter decoder. The resolver records the matches it visits during composition. The listing module renders the resulting preset and the recorded matches.

~~~mermaid
flowchart LR
  Author([Author]) -->|requests preset| CLI[cli.py]
  subgraph Reading
    Source[source.py] -->|passes exact name| Metadata[metadata.py]
  end
  subgraph Composition
    Imports[imports.py] -->|checks effective preset| Metadata
  end
  CLI -->|reads frontmatter| Source
  CLI -->|resolves selected preset| Imports
  CLI -->|passes matches and fields| Output[listing.py]
  Output -->|checks bytes| Limits[limits.py]
  classDef changed fill:#c8e6c9,stroke:#2e7d32
  classDef context fill:#f5f5f5,stroke:#9e9e9e
  class CLI,Source,Metadata,Imports,Output changed
  class Author,Limits context
~~~

### Frontmatter

- **Selection.**
  The decoder checks the shape of every preset. It keeps only the exact requested key for the checks that depend on the receiving Markdown document.
- **Scope.**
  The command reads the Markdown head and the YAML settings it needs. A broken import in a sibling preset stays unread.

### Resolution and output

- **Match.**
  Each record identifies the importer, selector location, target path and matched declarations. Only explanation requests collect these records.
- **Origins.**
  The response uses the physical declarations retained by composition. The resolver coalesces equal contributions and orders their origins by location.
- **Limits.**
  The encoder counts UTF-8 bytes as it works, including the final line feed. After rechecking the YAML captures, the command writes the complete response to stdout as UTF-8.

## Behaviour

### Explain a nested preset

Two matched presets import the same capability. The author sees the two routes and one declaration for the level.

~~~mermaid
sequenceDiagram
  actor Author
  box rgb(200,230,201) Inspection
  participant CLI as cli.py
  participant Decoder as metadata.py
  participant Resolver as imports.py
  participant Output as listing.py
  end
  Author->>CLI: Explain review in review.md
  CLI->>Decoder: Read frontmatter via source.py
  Decoder-->>CLI: Return only review after shape checks
  CLI->>Resolver: Compose review with match recording
  loop First visit to each selector
    Resolver->>Resolver: Record matches in declaration order
    Resolver->>Resolver: Follow each match depth first
  end
  Resolver-->>CLI: Return effective preset and origins
  CLI->>Output: Encode fields and matches within byte limit
  Output-->>CLI: Return complete JSON with line feed
  CLI->>CLI: Recheck captured YAML files
  CLI-->>Author: Write one response
~~~

- **First visit.**
  The resolver records the selector before following the first matching edge. A cached declaration supplies its values without repeating its own selectors.
- **Failure.**
  A missing key, invalid composition or exceeded budget leaves standard output empty.

## What Changed

### Command line

- **Inspection.**
  The command checks incompatible options before routing to help, verification or another output mode.
- **Preset discovery.**
  Ordinary listing requests all declarations and renders its existing selection response.

## Reading Order

1. **[cli.py](https://github.com/m2ux/prosiform/blob/848e054f8461ed5dcdc53af26638dd244b0b3787/src/prosiform/cli.py#L1936-L2043)** — request validation and the shared inspection path.
2. **[source.py](https://github.com/m2ux/prosiform/blob/848e054f8461ed5dcdc53af26638dd244b0b3787/src/prosiform/source.py#L358-L379)** — passing the key alongside the frontmatter span.
3. **[metadata.py](https://github.com/m2ux/prosiform/blob/848e054f8461ed5dcdc53af26638dd244b0b3787/src/prosiform/metadata.py#L644-L748)** — the boundary between shape checks and receiving rules.
4. **[imports.py](https://github.com/m2ux/prosiform/blob/848e054f8461ed5dcdc53af26638dd244b0b3787/src/prosiform/imports.py#L603-L654)** — recording each selector in traversal order.
5. **[listing.py](https://github.com/m2ux/prosiform/blob/848e054f8461ed5dcdc53af26638dd244b0b3787/src/prosiform/listing.py#L33-L110)** — effective field projection and bounded encoding.
6. **[Invocation guide](https://github.com/m2ux/prosiform/blob/848e054f8461ed5dcdc53af26638dd244b0b3787/invocation.md#L128-L146)** — worked example and scope.
7. **[Authoring checks](https://github.com/m2ux/prosiform/blob/848e054f8461ed5dcdc53af26638dd244b0b3787/checks/tests/test_authoring.py#L138-L160)** — executing the guide and checking publication.

## Risks and Watch Points

- **Overlapping reach.**
  The [diamond fixture](https://github.com/m2ux/prosiform/blob/848e054f8461ed5dcdc53af26638dd244b0b3787/fixtures/listing/an-explanation-traces-effective-preset-fields/manifest.toml#L1-L79) distinguishes separate selectors from a shared origin.
- **Validation scope.**
  The [inspection tests](https://github.com/m2ux/prosiform/blob/848e054f8461ed5dcdc53af26638dd244b0b3787/src/tests/test_preset_listing.py#L329-L346) distinguish malformed declarations from unrelated receiving constraints.
