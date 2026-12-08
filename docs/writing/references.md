# References

What a link means to the bundle.

## Why

An author needs to know whether a link's target travels inside the bundle or stays a link as written.

## Example

One procedure carries four kinds of link:

![Two sources beside their bundle: the first link rewritten to #tests, and the image, remote address and link to a document declaring nothing carried as written.](../images/references.svg)

*Only the first link was rewritten.*

## The basics

- **Every link is a reference.**
  The run decides what each [**reference**](../glossary.md#day-one-terms) means before it bundles anything.
- **The target answers.**
  The document a link names, its [**target**](../glossary.md#references), decides, never the source linking it ([Sources](sources.md#the-basics)).
- **A dependency names a declaring document.**
  A reference is a [**dependency**](../glossary.md#references) when it carries no scheme and no authority and names a Markdown document that declares `prosiform`, or a section of one.
- **A dependency is followed, bundled and rewritten.**
  Its link points at the [**destination**](../glossary.md#addressing) the bundle gives its target ([Destinations](../internals/destinations.md)).
- **Everything else is text.**
  Any other reference is carried byte for byte and never opened ([What is carried as text](#what-is-carried-as-text)).
- **A fragment selects one section.**
  A reference with no fragment selects the whole document, and one such as `rules.md#tests` selects one [**section**](../glossary.md#day-one-terms).
- **A mark changes how the target is bundled.**
  A mark opening a link's text is an [**operator**](../glossary.md#references) ([Operators](operators.md)).
- **A substitution is asked first.**
  A reference that a [**substitution mapping**](../glossary.md#references) of the writing document redirects is a dependency on the substitute, whatever its authored path names ([Substitution](substitution.md)).

```mermaid
flowchart TD
  Ref["a reference in selected content"] --> Scheme{"carries a scheme<br/>or an authority?"}
  Scheme -- yes --> Text["text: carried as authored, never opened"]
  Scheme -- no --> Mapped{"a subst key of the writing<br/>document names its identity?"}
  Mapped -- yes --> Sub["substitute: resolved from<br/>the key's document"]
  Mapped -- no --> Declares{"names a Markdown document<br/>that declares prosiform?"}
  Declares -- no --> Text
  Declares -- yes --> Dep["dependency: followed,<br/>bundled, rewritten"]
  Sub --> Dep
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

### What is carried as text

These are no dependency: any image, and a link to a remote address, to a non-Markdown file, or to a document that declares nothing or does not exist.

- No scheme is fetched or judged.
- A document that declares nothing adds no content, no layout group and nothing to any source budget ([Sources](sources.md#the-basics)).
- Image syntax embeds, so a document an image names is not bundled.

An image or a link to a non-Markdown file is a [**resource**](../glossary.md#references). The run publishes, and warns once that a resource the bundle names may not be found where the bundle is read.

A mark makes none of these a dependency ([Operators](operators.md#what-is-refused)).

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| A fragment names no heading in its document | `E_TARGET_NOT_FOUND` | Spell the heading's slug, or add the heading |
| A fragment names a heading nested in a list or a block quote | `E_NESTED_SECTION_TARGET` | Name the document-level section holding it |
| A fragment names a slug two headings share | `E_AMBIGUOUS_SOURCE_HEADING` | Retitle one |
| A bundle names an image or a non-Markdown file | `W_RESOURCE_PORTABILITY` | A warning; nothing, where the reader can reach the resource |

## Contract

The design states these rules under [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d505142ce07d5f4cf08b15b15c2c5104f0340147/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling), [Input and output contract](https://github.com/m2ux/prosiform/blob/d505142ce07d5f4cf08b15b15c2c5104f0340147/artifacts/planning/2026-10-17-prosiform-v1/design.md#input-and-output-contract), [Section extraction and output hierarchy](https://github.com/m2ux/prosiform/blob/d505142ce07d5f4cf08b15b15c2c5104f0340147/artifacts/planning/2026-10-17-prosiform-v1/design.md#section-extraction-and-output-hierarchy), [Source-heading resolution](https://github.com/m2ux/prosiform/blob/d505142ce07d5f4cf08b15b15c2c5104f0340147/artifacts/planning/2026-10-17-prosiform-v1/design.md#source-heading-resolution) and [Resources are text](https://github.com/m2ux/prosiform/blob/d505142ce07d5f4cf08b15b15c2c5104f0340147/artifacts/planning/2026-10-17-prosiform-v1/design.md#resources-are-text), held by these [fixtures](../../fixtures/README.md):
[a-declaring-document-is-a-dependency](../../fixtures/reference/a-declaring-document-is-a-dependency),
[a-declaring-reference-is-bundled](../../fixtures/traversal/a-declaring-reference-is-bundled),
[resources-are-not-dependencies](../../fixtures/traversal/resources-are-not-dependencies),
[a-scheme-and-an-authority-in-selected-content](../../fixtures/normalization/a-scheme-and-an-authority-in-selected-content),
[a-silent-target-is-text](../../fixtures/inclusion/a-silent-target-is-text),
[an-oversized-silent-target-is-text](../../fixtures/inclusion/an-oversized-silent-target-is-text),
[a-link-naming-no-document-is-text](../../fixtures/inclusion/a-link-naming-no-document-is-text),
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
