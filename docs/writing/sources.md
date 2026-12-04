# Sources

The Markdown files a run reads, and what makes one part of a bundle.

## Why

One fixed rule says which files a run opens, and what a file must say to be carried into a [**bundle**](../glossary.md#day-one-terms).

## Example

Both files declare `prosiform`, and the first links the second in the directory above:

![Two sources, each opening with frontmatter declaring prosiform, beside their bundle: both documents with no frontmatter, and the link pointing at #tests.](../images/source.svg)

*Each declaration is read and dropped, and the link's `..` is resolved.*

## The basics

- **A source is a Markdown file.**
  Every file a run opens is a [**source document**](../glossary.md#day-one-terms), opened once.
- **A document is bundled because it says so.**
  A `prosiform` mapping in leading [**frontmatter**](../glossary.md#sources), the block [Frontmatter](frontmatter.md) states, is the document's [**declaration**](../glossary.md#day-one-terms). An empty `prosiform: {}` declares too.
- **A link to a declaring document is carried.**
  It is a [**dependency**](../glossary.md#references).
- **Any other link is text.**
  A link naming a document that declares nothing, or one that does not exist, is emitted as authored. The run reads the first's frontmatter and no further byte.
- **A link resolves from the directory of the file that wrote it.**
  The document it reaches is its [**target**](../glossary.md#references). A link resolves first, and the target's own declaration then decides whether it is bundled.
- **Where a file sits decides nothing.**
  One document reached by two sources is one answer, and a link may name a declaring document above the working directory.
- **The entry declares too.**
  The run refuses an [**entry reference**](../glossary.md#day-one-terms) to a document declaring nothing, before it reads any source.
- **The working directory confines the run.**
  The run captures the directory it is started in once. An entry reference resolves from it, and every path a diagnostic names is written from it.

```mermaid
flowchart LR
  Doc["modes/plan-mode.md"] -- "resolves from the file's own directory" --> Ask{"does the target<br/>declare prosiform?"}
  Ask -- "declares" --> Rules["../rules/common.md<br/><i>bundled</i>"]
  Ask -. "declares nothing, carried as authored" .-> Guide["../library/guide.md"]
```

*Figure 1. The Target's Declaration Decides Whether a Link Is Bundled.*

## In depth

### Capture

The run keeps each source's path, bytes, hash and metadata together, and rechecks each before [**publication**](../glossary.md#checking-and-delivery). A source that changed fails the run, and a failed run writes nothing. Only regular files are sources, on a path carrying no symbolic link.

### The working directory

An entry's parent segments, as in `../guide.md`, resolve from the working directory too, so an entry may sit above it.

The run refuses an entry written as `/guide.md`, `C:/guide.md` or `//example.com/guide.md`. Inside a source, such a link is text.

### The profile

Sources are parsed under one versioned grammar, the [**profile**](../glossary.md#the-act-and-the-artifact) `prosiform-markdown`, which `pf -v` reports: CommonMark with pipe tables and double-tilde strikethrough. Task-list markers are kept as written.

- A source is valid UTF-8, and the run decodes nothing with replacement characters. One leading byte-order mark is removed.
- The suffixes `.md` and `.markdown` are recognized in any letter case.
- Raw HTML in selected content is refused, except a [command block](#command-blocks), as [What is refused](#what-is-refused) states for a footnote, a wiki link and a heading attribute.

### Command blocks

A command block is a paragraph whose inline content opens with `<big><pre>` and closes with `</pre></big>`, spelled exactly so, on one line or several:

```markdown
<big><pre>
pf -o '[**&lt;folder&gt;**](terms.md#folder)' &#92;
  [**&lt;entry&gt;**](#entry)
</pre></big>
```

A bundle is read as text, so the run emits the block as its content and never runs it:

```markdown
pf -o '[<folder>](#folder)' \
  [<entry>](#entry)
```

- The tags are dropped, with any line they leave empty.
- Links are followed and rewritten as any paragraph's are. Strong emphasis enclosing a link's whole text is unwrapped, and other emphasis stays.
- Each character reference the parser decodes as text is written as its character, as `&lt;` is `<`. One stays as written in a code span, a link's destination or title, an autolink, after a backslash, and where it names no character.
- A line left opening with a character the parser would read as a block, such as a decoded `>` or a leading `#`, takes a backslash before it. A line opening with a list number takes one before the delimiter.
- A backslash ending a line is a hard line break, so lines keep their source breaks.
- Outside a block, character references and emphasis are emitted as written.
- Validation reads the raw `<folder>` a decoded reference leaves as the text it spells.

A wrapper spelled any other way is raw HTML: `<pre>` or `<big>` alone, one left unclosed in its paragraph, or one carrying an attribute.

### Text that is not a source

A link in a code span, a fenced block or an indented block is not followed, except a diagram's link lines, which [Diagram Links](diagram-links.md) covers. The run infers no dependency from a bare path in prose.

### Why a source is read whole

The run parses the complete file even when one [**section**](../glossary.md#day-one-terms) is selected: a fragment needs the whole heading index, and a reference-style link the whole document's definitions.

What a file holds fails the run only where the run needed it, so an unselected sibling section may carry a broken link. A file still fails for a reason about the file itself: an unreadable encoding, or nesting beyond the [`nesting` budget](../../invocation.md#budgets). The run reports an inability to index the source safely.

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| An entry reference names a document that declares nothing | `E_TARGET_NOT_FOUND` | Declare `prosiform` in it |
| The entry, or another target the run must read, is missing or is no regular file | `E_TARGET_NOT_FOUND` | Name an existing document |
| An entry is an absolute path or a drive path, or carries a scheme or an authority | `E_SOURCE_OUTSIDE_ROOT` | Write a relative path |
| A source's path carries a symbolic link | `E_SOURCE_SYMLINK` | Name the link's target |
| A source cannot be opened or read | `E_SOURCE_ACCESS` | Check path and permissions |
| A source changed, disappeared or resolves elsewhere before publication | `E_SOURCE_CHANGED` | Run again once sources stand still |
| A source is not valid UTF-8 | `E_INVALID_ENCODING` | Save it as UTF-8 |
| An entry names a suffix other than `.md` or `.markdown` | `E_UNSUPPORTED_ENTRY_SUFFIX` | Name a Markdown document |
| Selected content holds raw HTML, or a command-block wrapper spelled any other way | `E_RAW_HTML` | Write Markdown, or the exact wrapper |
| A footnote, a wiki link or a heading attribute would name a dependency or a section | `E_UNSUPPORTED_CONSTRUCT` | Write an ordinary link or heading |
| A construct anywhere in an opened file nests deeper than the `nesting` budget | `E_RESOURCE_LIMIT` | Flatten it, or raise the budget |



## Contract

Design rules, under [Explicitly linked source structure](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#explicitly-linked-source-structure), [Reference normalization and path identity](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#reference-normalization-and-path-identity), [Source consistency](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#source-consistency), [Markdown and source-heading profile](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#markdown-and-source-heading-profile) and [Validation scope](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#validation-scope), then their [fixtures](../../fixtures/README.md):

- **Declaration:**
  [an-empty-block-declares](../../fixtures/inclusion/an-empty-block-declares), [no-block-does-not-declare](../../fixtures/inclusion/no-block-does-not-declare), [a-declaring-target-is-bundled](../../fixtures/inclusion/a-declaring-target-is-bundled), [a-silent-target-is-text](../../fixtures/inclusion/a-silent-target-is-text), [a-probe-follows-no-link](../../fixtures/inclusion/a-probe-follows-no-link), [a-link-naming-no-document-is-text](../../fixtures/inclusion/a-link-naming-no-document-is-text), [an-entry-naming-a-silent-document](../../fixtures/inclusion/an-entry-naming-a-silent-document)
- **Resolution:**
  [a-target-above-the-writing-directory-is-bundled](../../fixtures/inclusion/a-target-above-the-writing-directory-is-bundled), [a-declaring-target-above-the-working-directory-is-bundled](../../fixtures/inclusion/a-declaring-target-above-the-working-directory-is-bundled), [a-silent-target-above-is-text](../../fixtures/inclusion/a-silent-target-above-is-text), [a-second-reference-to-one-document](../../fixtures/traversal/a-second-reference-to-one-document)
- **Working directory:**
  [an-entry-above-the-working-directory](../../fixtures/confinement/an-entry-above-the-working-directory), [root-relative-entry-reference](../../fixtures/normalization/root-relative-entry-reference), [a-drive-path](../../fixtures/normalization/a-drive-path), [a-protocol-relative-url](../../fixtures/normalization/a-protocol-relative-url), [a-root-relative-reference-inside-a-source](../../fixtures/confinement/a-root-relative-reference-inside-a-source), [a-drive-path-inside-a-source](../../fixtures/confinement/a-drive-path-inside-a-source)
- **Capture:**
  [a-source-that-changes-during-bundling](../../fixtures/source-consistency/a-source-that-changes-during-bundling), [a-symlinked-source](../../fixtures/confinement/a-symlinked-source), [a-symlinked-directory-below-the-working-directory](../../fixtures/confinement/a-symlinked-directory-below-the-working-directory), [a-path-the-filesystem-cannot-open](../../fixtures/confinement/a-path-the-filesystem-cannot-open)
- **Profile:**
  [the-constructs-the-profile-supports](../../fixtures/profile/the-constructs-the-profile-supports), [task-markers-and-typography](../../fixtures/profile/task-markers-and-typography), [source-not-utf8](../../fixtures/profile/source-not-utf8), [markdown-suffixes-in-mixed-case](../../fixtures/profile/markdown-suffixes-in-mixed-case), [entry-suffix-outside-the-profile](../../fixtures/profile/entry-suffix-outside-the-profile), [raw-html-in-selected-content](../../fixtures/profile/raw-html-in-selected-content), [unsupported-construct](../../fixtures/profile/unsupported-construct)
- **Command blocks:**
  [a-command-block-is-emitted-as-its-content](../../fixtures/profile/a-command-block-is-emitted-as-its-content), [a-command-block-line-stays-its-paragraphs-text](../../fixtures/profile/a-command-block-line-stays-its-paragraphs-text), [a-command-block-line-opening-with-a-list-number-is-its-text](../../fixtures/profile/a-command-block-line-opening-with-a-list-number-is-its-text), [references-and-emphasis-outside-a-command-block-stay-as-written](../../fixtures/profile/references-and-emphasis-outside-a-command-block-stay-as-written), [a-pre-block-alone-is-raw-html](../../fixtures/profile/a-pre-block-alone-is-raw-html), [a-big-paragraph-alone-is-raw-html](../../fixtures/profile/a-big-paragraph-alone-is-raw-html), [an-unclosed-command-block-is-raw-html](../../fixtures/profile/an-unclosed-command-block-is-raw-html), [a-command-block-with-attributes-is-raw-html](../../fixtures/profile/a-command-block-with-attributes-is-raw-html)
- **Text that is not a source:**
  [a-link-in-a-code-example](../../fixtures/traversal/a-link-in-a-code-example), [bare-text-paths](../../fixtures/normalization/bare-text-paths)
- **Reading whole:**
  [an-unselected-broken-link](../../fixtures/validation-scope/an-unselected-broken-link), [the-sibling-once-closure-reaches-it](../../fixtures/validation-scope/the-sibling-once-closure-reaches-it), [an-unselected-construct-crosses-a-safety-limit](../../fixtures/file-wide-safety/an-unselected-construct-crosses-a-safety-limit)

## Next

[References](references.md) states what each link in a source means to the bundle.
