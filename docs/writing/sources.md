# Sources

The Markdown files a run reads, and what makes one part of a bundle.

## Why

A [**bundle**](../glossary.md#day-one-terms) can only be as good as the bytes the run read. An author needs to know which files a run opens, and what a file must say to be carried. One fixed rule answers both, so the same files always give the same answer.

## Example

Both files below declare `prosiform` in leading frontmatter, and the first links the second in the directory above. The run reads each declaration and drops it, and resolves the `..` before the link is rewritten:

![modes/review.md and rules.md on the left, each opening with frontmatter declaring prosiform. On the right, the bundle: Review Mode and Rules with no frontmatter, and the link now pointing at #tests.](../images/source.svg)

*Each declaration is read and dropped, and the `..` in the link is resolved before it disappears.*

## The basics

- **A source is a Markdown file on disk.**
  Every file a run opens is a [**source document**](../glossary.md#day-one-terms): a skill's entry point, the procedures it links, the rules those procedures cite. The run opens each one once, and decides everything about it from that one reading.
- **A document is bundled because it says so.**
  A document whose leading [**frontmatter**](../glossary.md#sources) carries a `prosiform` mapping declares, and an empty `prosiform: {}` declares too. [Frontmatter](frontmatter.md) states the block and its fields.
- **The mapping is the declaration.**
  The presence of the `prosiform` mapping is the document's [**declaration**](../glossary.md#day-one-terms). A document carrying no such mapping declares nothing.
- **A link to a declaring document is carried.**
  A link naming a document that declares is a [**dependency**](../glossary.md#references): the bundle carries what the link names.
- **A link to any other document is text.**
  A link naming a document that declares nothing is text, emitted as authored. The run reads that document's frontmatter and no further byte of it. A link naming a document that does not exist is text on the same ground, because nothing states the bundle answers for it.
- **A link resolves from its own file.**
  Each link carrying a path resolves from the directory of the file that wrote it, which is the path a reader would follow in an editor. The document it reaches is its [**target**](../glossary.md#references). A link resolves first, and the target's own declaration then decides whether it is bundled.
- **Where a file sits decides nothing.**
  One document reached by two sources is one answer. A link may name a declaring document anywhere, even above the working directory.
- **The entry declares too.**
  Every [**entry reference**](../glossary.md#day-one-terms) names a document that declares. The run refuses one naming a document that declares nothing, before it reads any source.
- **The working directory confines the run.**
  The run captures the directory it is started in once, at the start. An entry reference resolves from it, and every path a diagnostic names is written from it.

A link is asked one question, and its target answers it:

```mermaid
flowchart LR
  Doc["modes/plan-mode.md"] -- "resolves from the file's own directory" --> Ask{"does the target<br/>declare prosiform?"}
  Ask -- "declares" --> Rules["../rules/common.md<br/><i>bundled</i>"]
  Ask -. "declares nothing, carried as authored" .-> Guide["../library/guide.md"]
```

*Figure 1. A Link Resolves from Its Own File, and the Target's Declaration Decides Whether It Is Bundled.*

## In depth

### Capture

The run opens each distinct source once and keeps its path, bytes, hash and metadata together. Before [**publication**](../glossary.md#checking-and-delivery) it rechecks each one. A source that changed, disappeared or resolves elsewhere fails the run, because the path names other bytes than the ones the run validated. A failed run writes nothing, so no bundle is built from a file that has since moved.

Only regular files are sources. The run works around none of these, and refuses each:

- a path carrying a symbolic link
- a source that cannot be opened or read
- the entry, or another target the run must read, that is missing or is no regular file

### The working directory

An entry's parent segments, as in `../guide.md`, resolve from the working directory too, so an entry may sit above it.

An entry names nothing the working directory resolves when it is written as:

- an absolute path, as `/guide.md`
- a drive path, as `C:/guide.md`
- a reference carrying a scheme or an authority, as `//example.com/guide.md`

The run refuses such an entry. Inside a source, such a link is text.

### The profile

Sources are parsed under one versioned grammar, the [**profile**](../glossary.md#the-act-and-the-artifact) `prosiform-markdown`, which `pf -v` reports. It is CommonMark with pipe tables and double-tilde strikethrough. Task-list markers are kept as written, and are not rendered as checkboxes.

- **Encoding.**
  A source must be valid UTF-8. The run refuses a byte sequence that is not, and decodes nothing with replacement characters. One leading byte-order mark is tolerated and removed.
- **Suffixes.**
  `.md` and `.markdown` are recognized in any letter case. The run refuses an entry naming any other suffix.
- **Raw HTML.**
  The bundle is Markdown and nothing else, so the run refuses raw HTML in selected content. The one exception is a [command block](#command-blocks).
- **Unsupported constructs.**
  Footnotes, wiki links and heading attributes are outside the profile. The run refuses one where it would name a dependency or a section.

### Command blocks

A command block is a paragraph whose inline content opens with `<big><pre>` and closes with `</pre></big>`, spelled exactly so. It sits on one line or several, wherever a paragraph may stand. The example is a run of this page's own small source, which holds one:

```markdown
<big><pre>
pf -o '[**&lt;folder&gt;**](terms.md#folder)' &#92;
  [**&lt;entry&gt;**](#entry)
</pre></big>
```

A command block is written for a renderer, and a bundle is read as text, so the bundle emits the block as its content. The run of `pf` on that source writes:

```markdown
pf -o '[<folder>](#folder)' \
  [<entry>](#entry)
```

- **Tags.**
  The `<big><pre>` and `</pre></big>` tags are dropped, and so is a line they leave holding nothing else.
- **Links.**
  The links inside the block are followed and rewritten as any paragraph's are. A strong emphasis enclosing a link's whole text is unwrapped, and other emphasis stays.
- **Character references.**
  Each character reference the parser decodes as text is written as the character it names: `&lt;` as `<`, `&gt;` as `>` and `&#92;` as `\`.
- **References that stay.**
  A character reference stays as written in a code span, in a link's destination or title, in an autolink, and after a backslash. So does one naming no character.
- **Line openings.**
  The compaction can leave a line opening with a character the parser would read as a block of its own. Two such characters are the `>` a decoded `&gt;` writes and a `#` the dropped tags leave first. That line takes a backslash before the character, or before the delimiter after a list number, so every line stays the text of the block's paragraph.
- **Line breaks.**
  A backslash ending a line is a hard line break, so the lines keep the breaks the source wrote.
- **Outside a block.**
  Character references and emphasis outside a command block are emitted as written.
- **Validation.**
  Validation reads the raw `<folder>` a decoded reference leaves as the text it spells.

A wrapper spelled any other way is raw HTML, and the run refuses it: `<pre>` or `<big>` alone, a wrapper left unclosed in its paragraph, and a wrapper carrying an attribute.

### Text that is not a source

Two things inside a source look like local Markdown and are not followed.

- **A link inside code.**
  A link written inside a code span, a fenced block or an indented block is an example. The one exception is a diagram's own link lines, which [Diagram Links](diagram-links.md) covers.
- **A bare path in prose.**
  A bare path is text. The run does not infer a dependency from it.

### Why a source is read whole

The run parses the complete file even when only one [**section**](../glossary.md#day-one-terms) was selected. It needs the heading index of the whole document to resolve a fragment, and the definitions of the whole document to resolve a reference-style link.

What the file holds therefore fails the run only where the run needed it. An unselected sibling section may carry a broken link, and the run passes.

A file can still fail for a reason that is about the file and not about the selection: an unreadable encoding, or a nesting depth beyond the [`nesting` budget](../../invocation.md#budgets). The run reports that as an inability to index the source safely.

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| An entry reference names a document that declares nothing | `E_TARGET_NOT_FOUND` | Declare `prosiform` in that document's frontmatter, or name a document that declares |
| The entry, or another target the run must read, is missing or is no regular file | `E_TARGET_NOT_FOUND` | Name a document that exists |
| An entry is an absolute path or a drive path, or carries a scheme or an authority | `E_SOURCE_OUTSIDE_ROOT` | Name the document by a relative path from the working directory |
| A source's path carries a symbolic link | `E_SOURCE_SYMLINK` | Name the document the symbolic link points at |
| A source cannot be opened or read | `E_SOURCE_ACCESS` | Check the file's path and its permissions |
| A source changed, disappeared or resolves elsewhere before publication | `E_SOURCE_CHANGED` | Run again once the sources stand still |
| A source is not valid UTF-8 | `E_INVALID_ENCODING` | Save the file as UTF-8 |
| An entry names a suffix other than `.md` or `.markdown` | `E_UNSUPPORTED_ENTRY_SUFFIX` | Name a Markdown document |
| Selected content holds raw HTML, or a command-block wrapper spelled any other way | `E_RAW_HTML` | Write Markdown, or spell the wrapper `<big><pre>` and `</pre></big>` exactly |
| A footnote, a wiki link or a heading attribute would name a dependency or a section | `E_UNSUPPORTED_CONSTRUCT` | Write an ordinary Markdown link or heading |
| A construct anywhere in an opened file nests deeper than the `nesting` budget | `E_RESOURCE_LIMIT` | Flatten the construct, or raise the budget |

[Diagnostics](../running/diagnostics.md) states what each code means.

## Contract

The contract design states these rules in full:

- [Explicitly linked source structure](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#explicitly-linked-source-structure) states the declaration and what it makes of a link.
- [Reference normalization and path identity](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#reference-normalization-and-path-identity) states where a link and an entry resolve from, capture and the refusal of symbolic links.
- [Source consistency](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#source-consistency) states the recheck before publication.
- [Markdown and source-heading profile](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#markdown-and-source-heading-profile) states the grammar, the encoding, the suffixes, raw HTML and the command block.
- [Validation scope](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#validation-scope) states what reading a whole file may fail.

These [fixtures](../../fixtures/README.md) hold a build to them:

- **The declaration:**
  [an-empty-block-declares](../../fixtures/inclusion/an-empty-block-declares), [no-block-does-not-declare](../../fixtures/inclusion/no-block-does-not-declare), [a-declaring-target-is-bundled](../../fixtures/inclusion/a-declaring-target-is-bundled), [a-silent-target-is-text](../../fixtures/inclusion/a-silent-target-is-text), [a-probe-follows-no-link](../../fixtures/inclusion/a-probe-follows-no-link), [a-link-naming-no-document-is-text](../../fixtures/inclusion/a-link-naming-no-document-is-text) and [an-entry-naming-a-silent-document](../../fixtures/inclusion/an-entry-naming-a-silent-document).
- **Link resolution:**
  [a-target-above-the-writing-directory-is-bundled](../../fixtures/inclusion/a-target-above-the-writing-directory-is-bundled), [a-declaring-target-above-the-working-directory-is-bundled](../../fixtures/inclusion/a-declaring-target-above-the-working-directory-is-bundled), [a-silent-target-above-is-text](../../fixtures/inclusion/a-silent-target-above-is-text) and [a-second-reference-to-one-document](../../fixtures/traversal/a-second-reference-to-one-document).
- **The working directory:**
  [an-entry-above-the-working-directory](../../fixtures/confinement/an-entry-above-the-working-directory), [root-relative-entry-reference](../../fixtures/normalization/root-relative-entry-reference), [a-drive-path](../../fixtures/normalization/a-drive-path), [a-protocol-relative-url](../../fixtures/normalization/a-protocol-relative-url), [a-root-relative-reference-inside-a-source](../../fixtures/confinement/a-root-relative-reference-inside-a-source) and [a-drive-path-inside-a-source](../../fixtures/confinement/a-drive-path-inside-a-source).
- **Capture:**
  [a-source-that-changes-during-bundling](../../fixtures/source-consistency/a-source-that-changes-during-bundling), [a-symlinked-source](../../fixtures/confinement/a-symlinked-source), [a-symlinked-directory-below-the-working-directory](../../fixtures/confinement/a-symlinked-directory-below-the-working-directory) and [a-path-the-filesystem-cannot-open](../../fixtures/confinement/a-path-the-filesystem-cannot-open).
- **The profile:**
  [the-constructs-the-profile-supports](../../fixtures/profile/the-constructs-the-profile-supports), [task-markers-and-typography](../../fixtures/profile/task-markers-and-typography), [source-not-utf8](../../fixtures/profile/source-not-utf8), [markdown-suffixes-in-mixed-case](../../fixtures/profile/markdown-suffixes-in-mixed-case), [entry-suffix-outside-the-profile](../../fixtures/profile/entry-suffix-outside-the-profile), [raw-html-in-selected-content](../../fixtures/profile/raw-html-in-selected-content) and [unsupported-construct](../../fixtures/profile/unsupported-construct).
- **Command blocks:**
  [a-command-block-is-emitted-as-its-content](../../fixtures/profile/a-command-block-is-emitted-as-its-content), [a-command-block-line-stays-its-paragraphs-text](../../fixtures/profile/a-command-block-line-stays-its-paragraphs-text), [a-command-block-line-opening-with-a-list-number-is-its-text](../../fixtures/profile/a-command-block-line-opening-with-a-list-number-is-its-text) and [references-and-emphasis-outside-a-command-block-stay-as-written](../../fixtures/profile/references-and-emphasis-outside-a-command-block-stay-as-written).
- **Wrappers that are raw HTML:**
  [a-pre-block-alone-is-raw-html](../../fixtures/profile/a-pre-block-alone-is-raw-html), [a-big-paragraph-alone-is-raw-html](../../fixtures/profile/a-big-paragraph-alone-is-raw-html), [an-unclosed-command-block-is-raw-html](../../fixtures/profile/an-unclosed-command-block-is-raw-html) and [a-command-block-with-attributes-is-raw-html](../../fixtures/profile/a-command-block-with-attributes-is-raw-html).
- **Text that is not a source:**
  [a-link-in-a-code-example](../../fixtures/traversal/a-link-in-a-code-example) and [bare-text-paths](../../fixtures/normalization/bare-text-paths).
- **Reading a source whole:**
  [an-unselected-broken-link](../../fixtures/validation-scope/an-unselected-broken-link), [the-sibling-once-closure-reaches-it](../../fixtures/validation-scope/the-sibling-once-closure-reaches-it) and [an-unselected-construct-crosses-a-safety-limit](../../fixtures/file-wide-safety/an-unselected-construct-crosses-a-safety-limit).

The first command-block fixture holds the same behaviour with sample text of its own. A run reads that text and never runs it, so the command it spells is no worked invocation.

## Next

[References](references.md) states what each link in a source means to the bundle.
