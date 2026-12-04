# References

What a link means to the bundle.

## Why

For every link, an author needs to know whether its target travels inside the bundle or stays a link as written.

## Example

One procedure carries four kinds of link:

![modes/review.md and modes/rules.md on the left. On the right, the bundle: the first link rewritten to #tests, and the image, remote address and link to library/guide.md, which declares nothing, carried exactly as written.](../images/references.svg)

*Only the first link was rewritten, and the run warned once that the bundle names a resource.*

## The basics

- **Every link is a reference.**
  The run decides what each [**reference**](../glossary.md#day-one-terms) means before it bundles anything.
- **The target answers.**
  The document a link names, its [**target**](../glossary.md#references), decides, never the source linking it. [Sources](sources.md#the-basics) states resolution and declaration.
- **A dependency names a declaring document.**
  A reference is a [**dependency**](../glossary.md#references) when it carries no scheme and no authority and names a Markdown document that declares `prosiform`, or a section of one.
- **A dependency is followed, bundled and rewritten.**
  Its link points at the [**destination**](../glossary.md#addressing) the bundle gives its target, as [Destinations](../internals/destinations.md) states.
- **Everything else is text.**
  Any other reference is carried byte for byte and never opened, as [What is carried as text](#what-is-carried-as-text) lists.
- **A fragment selects one section.**
  A reference with no fragment selects the whole document, and one such as `rules.md#tests` selects one [**section**](../glossary.md#day-one-terms).
- **A mark changes how the target is bundled.**
  A mark opening a link's text is an [**operator**](../glossary.md#references), as [Operators](operators.md) states.
- **A substitution is asked first.**
  A reference that a [**substitution mapping**](../glossary.md#references) of the writing document redirects is a dependency on the substitute, whatever its authored path names, as [Substitution](substitution.md) states.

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

*Figure 1. A Subst Key Is Asked First, Then the Target's Declaration.*

## In depth

### Whole documents and sections

- **The whole document.**
  It is the document's body with its [**preamble**](../glossary.md#sources), less frontmatter. An empty fragment selects it too.
- **One section.**
  It is a document-level heading and its subsections, ending before the next heading of equal or higher level.
- **Only a heading names a section.**
  A fragment is looked up in the document's own heading index as spelled, so `#Run` and `#run` differ.
- **A fragment alone.**
  A link such as `#tests` names a section of the document that writes it.
- **A link title.**
  It selects [presets](../glossary.md#sources) of its target, as [Presets](presets.md#title-grammar) states.

A fragment must name one document-level heading, and the [refusal table](#what-is-refused) lists each defect. The run selects every document before it reads their presets, so it reports such a defect ahead of a failure of the [alternatives](../glossary.md#sources) or presets its references pick and select.

### What is carried as text

These are no dependency: any image, and a link to a remote address, to a non-Markdown file, or to a document that declares nothing or does not exist.

- **A remote address.**
  No scheme is fetched or judged.
- **A document that declares nothing.**
  It adds no content, no layout group and nothing to any source budget, as [Sources](sources.md#the-basics) states.
- **An image.**
  Image syntax embeds, so a document an image names is not bundled.

An image or a link to a non-Markdown file is a [**resource**](../glossary.md#references). The run publishes, and warns once that a resource the bundle names may not be found where the bundle is read.

A mark makes none of these a dependency, and [Operators](operators.md#what-is-refused) states the refusal.

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| A fragment names no heading in its document | `E_TARGET_NOT_FOUND` | Spell the heading's slug, or add the heading |
| A fragment names a heading nested inside a list or a block quote | `E_NESTED_SECTION_TARGET` | Name the document-level section holding it |
| A fragment names a slug two headings of the document share | `E_AMBIGUOUS_SOURCE_HEADING` | Retitle one heading |
| A bundle names an image or a non-Markdown file: the run publishes and warns | `W_RESOURCE_PORTABILITY` | Nothing, where the reader can reach the resource |

[Diagnostics](../running/diagnostics.md) states what each code means.

## Contract

The contract design states these rules under [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling), [Input and output contract](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#input-and-output-contract), [Section extraction and output hierarchy](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#section-extraction-and-output-hierarchy), [Source-heading resolution](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#source-heading-resolution) and [Resources are text](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#resources-are-text). These [fixtures](../../fixtures/README.md) hold a build to them:

- **Dependencies:**
  [a-declaring-document-is-a-dependency](../../fixtures/reference/a-declaring-document-is-a-dependency), [a-declaring-reference-is-bundled](../../fixtures/traversal/a-declaring-reference-is-bundled)
- **Text:**
  [resources-are-not-dependencies](../../fixtures/traversal/resources-are-not-dependencies), [a-scheme-and-an-authority-in-selected-content](../../fixtures/normalization/a-scheme-and-an-authority-in-selected-content), [a-silent-target-is-text](../../fixtures/inclusion/a-silent-target-is-text), [an-oversized-silent-target-is-text](../../fixtures/inclusion/an-oversized-silent-target-is-text), [a-link-naming-no-document-is-text](../../fixtures/inclusion/a-link-naming-no-document-is-text)
- **Resources:**
  [a-relative-resource-warns](../../fixtures/traversal/a-relative-resource-warns), [an-image-naming-a-local-document](../../fixtures/resource/an-image-naming-a-local-document), [a-bundle-naming-no-resource-does-not-warn](../../fixtures/resource/a-bundle-naming-no-resource-does-not-warn)
- **Whole documents:**
  [whole-document](../../fixtures/identity/whole-document), [an-empty-fragment](../../fixtures/normalization/an-empty-fragment)
- **Sections:**
  [section-to-the-next-sibling](../../fixtures/extraction/section-to-the-next-sibling), [a-subsection-inside-the-section](../../fixtures/extraction/a-subsection-inside-the-section), [a-link-to-another-section-of-the-same-file](../../fixtures/self-reference/a-link-to-another-section-of-the-same-file)
- **Refused fragments:**
  [a-reference-naming-no-heading-of-a-declaring-document](../../fixtures/reference/a-reference-naming-no-heading-of-a-declaring-document), [an-ordinal-names-no-source-heading](../../fixtures/identity/an-ordinal-names-no-source-heading), [nested-section-target](../../fixtures/extraction/nested-section-target), [a-list-item-heading-as-a-target](../../fixtures/extraction/a-list-item-heading-as-a-target), [two-headings-sharing-a-slug](../../fixtures/identity/two-headings-sharing-a-slug)
- **Report order:**
  [a-directive-naming-a-shared-fragment-and-two-alternatives-reports-the-fragment](../../fixtures/composition/a-directive-naming-a-shared-fragment-and-two-alternatives-reports-the-fragment)

## Next

[Operators](operators.md) states the marks that change how a link's target is bundled.
