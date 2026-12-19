# References

What a link means to the bundle.

## Why

An author needs to know whether a link's target travels inside the bundle or stays a link as written.

## Example

One procedure carries links of several kinds:

![Two sources beside their bundle: the first link rewritten to #tests, and the image, remote address and link to a document declaring nothing carried as written.](../images/references.svg)

*Only the first link was rewritten.*

## The basics

- **Every link is a reference.**
  The run decides what each [**reference**](../glossary.md#day-one-terms) means before it bundles anything.
- **The target answers.**
  For a Markdown link, its [**target**](../glossary.md#references) supplies its own declaration ([Sources](sources.md#the-basics)).
- **A dependency names declaring content.**
  A reference is a [**dependency**](../glossary.md#references) when it names a local Markdown document that declares `prosiform`, a section of one, or an eligible structured value.
- **A dependency is followed, bundled and rewritten.**
  Its link points at the [**destination**](../glossary.md#addressing) the bundle gives its target ([Destinations](../internals/destinations.md)).
- **Resources are text.**
  Links and images listed under [What is carried as text](#what-is-carried-as-text) retain their destinations as authored.
- **A fragment selects one section.**
  A reference with no fragment selects the whole document, and one such as `rules.md#tests` selects one [**section**](../glossary.md#day-one-terms).
- **A mark changes how the target is bundled.**
  A mark opening a link's text is an [**operator**](../glossary.md#references) ([Operators](operators.md)).
- **A substitution is asked first.**
  The [**substitution mapping**](../glossary.md#references) supplies the effective target. Check mode and normal builds check it after the applying presets are settled ([Substitution](substitution.md)).

```mermaid
flowchart TD
  Ref["a reference in selected content"] --> Resolve["apply the selected substitution"]
  Resolve --> Kind{"what does the effective target name?"}
  Kind -- "image, remote link or other resource" --> Text["carry the destination as authored"]
  Kind -- "local Markdown" --> Md{"what does the document supply?"}
  Kind -- "local data pointer" --> Data{"does the declared value resolve?"}
  Md -- "missing file or unresolved section" --> Error["report the referring site"]
  Md -- "existing document without a declaration" --> Text
  Md -- "declaring document or section" --> Dep["bundle the selected content<br/>and rewrite the link"]
  Data -- "missing, invalid or out of scope" --> Error
  Data -- "yes" --> Dep
```

*Figure 1. How a Reference Is Classified.*

## In depth

### Whole documents and sections

- The whole document is its body with its [**preamble**](../glossary.md#sources), less frontmatter. An empty fragment selects it too.
- One section is a document-level heading and its subsections, ending before the next heading of equal or higher level.
- A fragment must name one document-level heading. The lookup uses the document's own heading index as spelled, so `#Run` and `#run` differ.
- A link such as `#tests` names a section of its own document.
- A link title selects [presets](../glossary.md#sources) of its target ([Presets](presets.md#title-grammar)).

The run validates preset declarations as it reads each document. An invalid declaration, a [run-scoped preset](substitution.md#scope) selected off the entry or a conflict between the entry's run-scoped substitutions can be reported before a fragment error. The run validates the fragments of the references it is following before checking how their document-scoped presets combine.

### Structured values

With `workflow.schema.json` in the selected preset's [`data.files`](frontmatter.md#data), the [enum fixture](../../fixtures/structured-keys/one-enum-serves-two-links) selects a list. JSON Schema is read as ordinary JSON data. Its validation keywords and references have no role in the selection.

A [**data pointer**](../glossary.md#references) begins with a slash after URI decoding. Each token follows one exact mapping key. Use `~0` for a tilde and `~1` for a slash within a key. A list can be selected whole.

Each ordinary link to the same effective file and key path shares a destination containing the selected value as literal JSON. Use [immediate composition](composition.md#the-target) to place a copy beneath a step.

The [review policy example](../../example/structured-keys/README.md) runs both placements with selected substitutions and verifies their origins.

### What is carried as text

Images, remote addresses and links to existing Markdown documents that declare nothing keep their authored destinations. The non-declaring document's fragment is kept as written.

A bare YAML or JSON link, an empty data fragment and a named data fragment are resources. Only a slash-led data fragment requests selection.

- No scheme is fetched or judged.
- A document that declares nothing adds no content, no layout group and nothing to any source budget ([Sources](sources.md#the-basics)).
- Image syntax embeds, so a document an image names is not bundled.

The run warns once that a local [**resource**](../glossary.md#references) the bundle names may be unavailable where the bundle is read.

A mark makes none of these a dependency ([Operators](operators.md#what-is-refused)).

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| A selected link's effective local Markdown file is missing | `E_TARGET_NOT_FOUND` | Supply the file or select a [substitution](substitution.md) that resolves |
| A fragment names no heading in a declaring document | `E_TARGET_NOT_FOUND` | Spell the heading's slug, add it or substitute the fragment |
| A fragment names a heading nested in a list or a block quote | `E_NESTED_SECTION_TARGET` | Name the document-level section holding it |
| A fragment names a slug two headings share | `E_AMBIGUOUS_SOURCE_HEADING` | Retitle one |
| A data pointer's effective file or key is missing | `E_TARGET_NOT_FOUND` | Fix the path or key, or select a [substitution](substitution.md#structured-data) that resolves |
| A pointer continues past a list or scalar | `E_TARGET_NOT_FOUND` | End the path at that value |
| A pointer is malformed | `E_INVALID_USAGE` | Use a slash-led path of exact mapping keys and escape slashes or tildes within a key |
| A requested or replacement data file is outside the selected declarations | `E_INVALID_USAGE` | Add the files to applicable [data declarations](frontmatter.md#data) |
| A data file holds invalid or ambiguous YAML or JSON | `E_INVALID_USAGE` | Supply one unambiguous value with string mapping keys |
| A data pointer asks for dispatch, deferral or a same-agent bundle | `E_UNSUPPORTED_CONSTRUCT` | Use an ordinary link or [immediate composition](composition.md#the-target) |
| A bundle names a local image or another resource | `W_RESOURCE_PORTABILITY` | A warning; nothing, where the reader can reach the resource |

## Contract

The design states these rules under [Link classification and resource handling](../design.md#link-classification-and-resource-handling), [Input and output contract](../design.md#input-and-output-contract), [Section extraction and output hierarchy](../design.md#section-extraction-and-output-hierarchy), [Source-heading resolution](../design.md#source-heading-resolution) and [Resources are text](../design.md#resources-are-text), held by these [fixtures](../../fixtures/README.md):
[a-declaring-document-is-a-dependency](../../fixtures/reference/a-declaring-document-is-a-dependency),
[a-declaring-reference-is-bundled](../../fixtures/traversal/a-declaring-reference-is-bundled),
[resources-are-not-dependencies](../../fixtures/traversal/resources-are-not-dependencies),
[a-scheme-and-an-authority-in-selected-content](../../fixtures/normalization/a-scheme-and-an-authority-in-selected-content),
[a-silent-target-is-text](../../fixtures/inclusion/a-silent-target-is-text),
[an-oversized-silent-target-is-text](../../fixtures/inclusion/an-oversized-silent-target-is-text),
[a-missing-local-link-is-refused](../../fixtures/inclusion/a-missing-local-link-is-refused),
[a-relative-resource-warns](../../fixtures/traversal/a-relative-resource-warns),
and [an-image-naming-a-local-document](../../fixtures/resource/an-image-naming-a-local-document).

Other fixtures are [a-bundle-naming-no-resource-does-not-warn](../../fixtures/resource/a-bundle-naming-no-resource-does-not-warn),
[whole-document](../../fixtures/identity/whole-document),
[an-empty-fragment](../../fixtures/normalization/an-empty-fragment),
[section-to-the-next-sibling](../../fixtures/extraction/section-to-the-next-sibling),
[a-subsection-inside-the-section](../../fixtures/extraction/a-subsection-inside-the-section),
[a-link-to-another-section-of-the-same-file](../../fixtures/self-reference/a-link-to-another-section-of-the-same-file),
[a-reference-naming-no-heading-of-a-declaring-document](../../fixtures/reference/a-reference-naming-no-heading-of-a-declaring-document),
[an-invalid-preset-declaration-preempts-a-missing-fragment](../../fixtures/reference/an-invalid-preset-declaration-preempts-a-missing-fragment),
[an-ordinal-names-no-source-heading](../../fixtures/identity/an-ordinal-names-no-source-heading),
[nested-section-target](../../fixtures/extraction/nested-section-target),
[a-list-item-heading-as-a-target](../../fixtures/extraction/a-list-item-heading-as-a-target),
[two-headings-sharing-a-slug](../../fixtures/identity/two-headings-sharing-a-slug),
and [a-directive-naming-a-shared-fragment-and-two-alternatives-reports-the-fragment](../../fixtures/composition/a-directive-naming-a-shared-fragment-and-two-alternatives-reports-the-fragment).

## Next

[Operators](operators.md) states the marks that change how a link's target is bundled.
