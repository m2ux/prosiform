# References

What a link means to the bundle.

## Why

A procedure says "adhering to the rules file", and the question is what that link means for the output. Either the rules file travels inside the bundle, or the sentence is left as written. An author needs to know which, for every link, before the run bundles anything.

## Example

One procedure carries four kinds of link, and only the first survives as a link into the bundle:

![modes/review.md and modes/rules.md on the left. On the right, the bundle: the first link rewritten to #tests, and the image, remote address and link to library/guide.md, which declares nothing, carried exactly as written.](../images/references.svg)

*The first link resolved and was rewritten. The other three are text, carried byte for byte, and the run warned once that the bundle names a resource.*

## The basics

- **Every link is a reference.**
  Every link inside a source is a [**reference**](../glossary.md#day-one-terms). The run decides what each one means before it bundles anything.
- **The target answers.**
  The question is asked of the document a link names, its [**target**](../glossary.md#references), and never of the source that links it. [Sources](sources.md#the-basics) states how a link resolves and what a declaration is.
- **A dependency names a declaring document.**
  A reference is a [**dependency**](../glossary.md#references) when it carries no scheme and no authority and names a Markdown document that declares `prosiform`, or a section of one.
- **A dependency is followed, bundled and rewritten.**
  The run follows a dependency and bundles its content. It rewrites the link to the [**destination**](../glossary.md#addressing) the bundle gives its target, as [Destinations](../internals/destinations.md) states.
- **Everything else is text.**
  Any other reference is carried as text, byte for byte, and never opened. [What is carried as text](#what-is-carried-as-text) lists each kind.
- **A fragment selects one section.**
  A reference with no fragment selects the whole document. A reference with a fragment, as in `rules.md#tests`, selects one [**section**](../glossary.md#day-one-terms).
- **A mark changes how the target is bundled.**
  A mark opening a link's text is an [**operator**](../glossary.md#references). It withholds the target from this bundle, or places it beneath the section writing the link, as [Operators](operators.md) states.

One question comes ahead of the target's declaration. A reference that a [**substitution mapping**](../glossary.md#references) of the writing document redirects is a dependency on the substitute, whatever its authored path names, as [Substitution](substitution.md) states.

The run asks its questions in this order:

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

*Figure 1. A Subst Key Is Asked First, Then the Target's Declaration Decides What a Reference Becomes.*

## In depth

### Whole documents and sections

- **The whole document.**
  A reference with no fragment, or an empty one, selects the whole document: its body with its [**preamble**](../glossary.md#sources), less frontmatter.
- **One section.**
  A reference with a fragment selects one section: a document-level heading and its subsections, ending before the next heading of equal or higher level.
- **Only a heading names a section.**
  A fragment is looked up in the original document's own heading index, exactly as spelled, so `#Run` and `#run` name different things.
- **A fragment alone.**
  A link holding a fragment alone, as in `#tests`, names a section of the document that writes it.
- **A link title.**
  A link's title selects [presets](../glossary.md#sources) of its target, as [Presets](presets.md#title-grammar) states.

A fragment must name one document-level heading. The run refuses a fragment that:

- names no heading in its document
- names a heading nested inside a list or a block quote
- names a slug two headings of the document share

The run reports each of these ahead of a failure of the [alternatives](../glossary.md#sources) or presets its references pick and select. It selects every document before it reads their presets.

### What is carried as text

A reference that is no dependency is emitted as authored and never opened:

| Reference | What happens |
| --- | --- |
| A link to a remote address | Emitted as authored. No scheme is fetched or judged. |
| A link to a document that declares nothing | Emitted as authored, as [Sources](sources.md#the-basics) states. It adds no content, no layout group and nothing to any source budget. |
| A link to a document that does not exist | Emitted as authored, as [Sources](sources.md#the-basics) states. |
| An image, whatever it names | Emitted as authored. Image syntax embeds, so a document named that way is not bundleable. |
| A link to a non-Markdown file | Emitted as authored. |

A bundle carrying an image or a link to a non-Markdown file is still a successful run. Each is a [**resource**](../glossary.md#references), and the run warns once that a resource the bundle names may not be found where the bundle is read.

A mark makes none of these bundleable. The run refuses a link whose text opens with a mark and names one of them, as [Operators](operators.md#what-is-refused) states.

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| A fragment names no heading in its document | `E_TARGET_NOT_FOUND` | Spell the fragment as the heading's own slug, or add the heading |
| A fragment names a heading nested inside a list or a block quote | `E_NESTED_SECTION_TARGET` | Name the document-level section holding it, or move the heading to the document level |
| A fragment names a slug two headings of the document share | `E_AMBIGUOUS_SOURCE_HEADING` | Retitle one of the two headings |
| A bundle names an image or a non-Markdown file: the run publishes and warns | `W_RESOURCE_PORTABILITY` | Nothing, where the bundle's reader can reach the resource |

[Diagnostics](../running/diagnostics.md) states what each code means.

## Contract

The contract design states these rules in full:

- [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling) states what makes a reference a dependency and what is carried as text.
- [Input and output contract](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#input-and-output-contract) states what a whole-document reference and a section reference select.
- [Section extraction and output hierarchy](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#section-extraction-and-output-hierarchy) states where a section ends and which headings root one.
- [Source-heading resolution](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#source-heading-resolution) states how a fragment finds its heading.
- [Resources are text](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#resources-are-text) states the resource warning.

These [fixtures](../../fixtures/README.md) hold a build to them:

- **Dependencies:**
  [a-declaring-document-is-a-dependency](../../fixtures/reference/a-declaring-document-is-a-dependency) and [a-declaring-reference-is-bundled](../../fixtures/traversal/a-declaring-reference-is-bundled).
- **Text:**
  [resources-are-not-dependencies](../../fixtures/traversal/resources-are-not-dependencies), [a-scheme-and-an-authority-in-selected-content](../../fixtures/normalization/a-scheme-and-an-authority-in-selected-content), [a-silent-target-is-text](../../fixtures/inclusion/a-silent-target-is-text), [an-oversized-silent-target-is-text](../../fixtures/inclusion/an-oversized-silent-target-is-text) and [a-link-naming-no-document-is-text](../../fixtures/inclusion/a-link-naming-no-document-is-text).
- **Resources:**
  [a-relative-resource-warns](../../fixtures/traversal/a-relative-resource-warns), [an-image-naming-a-local-document](../../fixtures/resource/an-image-naming-a-local-document) and [a-bundle-naming-no-resource-does-not-warn](../../fixtures/resource/a-bundle-naming-no-resource-does-not-warn).
- **Whole documents:**
  [whole-document](../../fixtures/identity/whole-document) and [an-empty-fragment](../../fixtures/normalization/an-empty-fragment).
- **Sections:**
  [section-to-the-next-sibling](../../fixtures/extraction/section-to-the-next-sibling), [a-subsection-inside-the-section](../../fixtures/extraction/a-subsection-inside-the-section) and [a-link-to-another-section-of-the-same-file](../../fixtures/self-reference/a-link-to-another-section-of-the-same-file).
- **Fragments the run refuses:**
  [a-reference-naming-no-heading-of-a-declaring-document](../../fixtures/reference/a-reference-naming-no-heading-of-a-declaring-document), [an-ordinal-names-no-source-heading](../../fixtures/identity/an-ordinal-names-no-source-heading), [nested-section-target](../../fixtures/extraction/nested-section-target), [a-list-item-heading-as-a-target](../../fixtures/extraction/a-list-item-heading-as-a-target) and [two-headings-sharing-a-slug](../../fixtures/identity/two-headings-sharing-a-slug).
- **The order of reports:**
  [a-directive-naming-a-shared-fragment-and-two-alternatives-reports-the-fragment](../../fixtures/composition/a-directive-naming-a-shared-fragment-and-two-alternatives-reports-the-fragment).

## Next

[Operators](operators.md) states the marks that change how a link's target is bundled.
