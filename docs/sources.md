# Sources

A run's raw material is Markdown files on disk: a skill's entry point, the procedures it links to, the rules those procedures cite. Every one of them is a **source**, and the run's answer can only be as good as the bytes it read.

Each file is opened once, and everything the run decides about it is decided from that one reading: whether it declares itself part of a bundle, which parts of it the bundle takes, and where its links lead.

Both files below declare `prosiform` in leading frontmatter, and the first links the second in the directory above. The run reads each declaration and drops it, and resolves the `..` before the link is rewritten:

![modes/review.md and rules.md on the left, each opening with frontmatter declaring prosiform. On the right, the bundle: Review Mode and Rules with no frontmatter, and the link now pointing at #tests.](images/source.svg)

*Each declaration is read and dropped, and the `..` in the link is resolved before it disappears.*

## Capture

The run opens each distinct source once and keeps its path, bytes, hash and metadata together. Before publication it rechecks each one. A source that changed, disappeared or now resolves elsewhere fails the run with `E_SOURCE_CHANGED`, because the bytes that were validated are no longer the bytes the path names. A failed run writes nothing rather than publishing a bundle built from a file that has since moved.

Only regular files are sources. A path carrying a symbolic link fails the run with `E_SOURCE_SYMLINK`, a source that cannot be opened or read with `E_SOURCE_ACCESS`, and a bundled target that is missing or is no regular file with `E_TARGET_NOT_FOUND`, rather than being worked around.

## The declaration

A document is bundled because it says so. A document whose leading frontmatter carries a `prosiform` mapping **declares**, an empty `prosiform: {}` too, and a link naming it is a dependency the bundle carries. A document carrying no `prosiform` mapping declares nothing: a link naming it is text, emitted as authored, and the run reads its frontmatter and no further byte of it. A link naming a document that does not exist is text on the same ground, because nothing states the bundle answers for it.

Each path-bearing link resolves from the directory of the file that wrote it — the path a reader would follow in an editor — and the target's own declaration then decides whether it is bundled. Nothing about where either file sits decides it, so one document reached by two sources is one answer, and a link may name a declaring document anywhere, even above the working directory.

```mermaid
flowchart LR
  Doc["modes/plan-mode.md"] -- "resolves from the file's own directory" --> Ask{"does the target<br/>declare prosiform?"}
  Ask -- "declares" --> Rules["../rules/common.md<br/><i>bundled</i>"]
  Ask -. "declares nothing, carried as authored" .-> Guide["../library/guide.md"]
```

*Figure 1. A Link Resolves from Its Own File, and the Target's Declaration Decides Whether It Is Bundled.*

Every entry reference names a document that declares. One naming a document that declares nothing fails with `E_TARGET_NOT_FOUND` before any source is read.

## The working directory

What confines a run is the invocation working directory, captured once at the start. An entry reference resolves from it, and every path a diagnostic names is written from it; an entry's parent segments resolve from it too. An entry written as an absolute path, a drive path, or with a scheme or an authority names nothing the working directory resolves, and fails with `E_SOURCE_OUTSIDE_ROOT`; inside a source, such a link is text.

## Frontmatter

Leading YAML frontmatter is read for metadata and excluded from the body. It opens on the first physical line with exactly `---` and closes at the next line exactly `---` or `...`. A byte-order mark may precede the opener.

The block is one YAML 1.2 Core mapping. Malformed YAML, a root that is not a mapping, duplicate keys, aliases, merge keys and custom tags fail the run with `E_INVALID_FRONTMATTER`, and an opener with no closer with `E_UNTERMINATED_FRONTMATTER`.

`prosiform` holds the conversion settings, and its presence is the declaration. Every key in `prosiform` is a **preset** name, and its value is a mapping of that preset's settings; a key holding anything else fails the run with `E_INVALID_CONVERSION_METADATA`. A document's `default` preset is in force wherever it is bundled, and a link selects its other presets by comma-separated names in that link's title, as [Selection](selection.md#presets-in-force) states. A preset holds the keys below, and a key outside them fails the run as an unknown field. A key naming a budget (`files`, `file-bytes`, `input-bytes`, `output-bytes`, `targets`, `links`, `nesting`, `depth`) or a caller's option (the output folder, the diagnostics format, check mode, the version, the help) is such a key: a budget bounds a bundle rather than a document, and those options are the caller's. `root` fails, at the top level or within a preset, with `E_INVALID_CONVERSION_METADATA`, naming the field: a link resolves from its own file's directory and its target's declaration decides whether it is bundled, while the working directory confines the run, so a declared root states nothing a run reads.

| Key | Holds |
| --- | --- |
| `group` | one single-entry mapping of a group name, containing neither `:` nor `/`, to an integer from `1` to `6` |
| `subst` | a mapping with required ordered `pairs` and optional `scope`, either `document` (the default) or `run` |
| `choice` | one nonempty string holding no line break, or a mapping of exactly `group` and `states`, making the preset an alternative |
| `stub` | one non-empty string holding no line break, which makes the named preset a trial stub |
| `brief` | one fragment naming a heading of the declaring document, as `"#given"`, which a dispatch of the document carries into the bundle dispatching it |
| `level` | one non-empty string holding no line break, the capability level the document's work needs, a word the workflow chooses |
| `levels` | a mapping of each level to a model name, each a non-empty string holding no line break, which the run's entry puts in force as the run's level map |
| `imports` | a list of entries, each a mapping of exactly `path` and `preset`, each a non-empty string holding no line break, naming one preset whose `levels` and `subst` pairs flatten into this one |

`brief: "#given"` names the section a dispatch selecting the preset carries as its [brief](dispatch.md#briefs): bundled into the dispatching bundle as a `↳` composition of it is, in a sub-section lifted from the dispatch around the dispatch line, its lead content above the line and its child sections beneath it, so the dispatching agent reads it before it hands the bundle on. A value that is not such a fragment, `other.md#given` among them, fails the run with `E_INVALID_CONVERSION_METADATA` naming the field, and a fragment naming a heading the document lacks fails the dispatch carrying it with `E_TARGET_NOT_FOUND`.

`level: judgement` names the level a dispatch of the document needs, and `levels: {retrieval: haiku, judgement: opus}` maps each level to the model a dispatch of it starts on; [Dispatch](dispatch.md#models) states which map a run reads and how the model is published. A `level` that is not such a string, and a `levels` that is not a mapping whose every key and value is one, fail the run with `E_INVALID_CONVERSION_METADATA` naming the field.

`group: {modes: 1}` joins the document to group `modes` at depth `1`, as [Hierarchy](hierarchy.md#groups) states; a link places the document under one group, and a consumer needing another placement selects another preset. A group name of hyphens, underscores and whitespace alone carries no word to head the group with, and fails the run with `E_INVALID_CONVERSION_METADATA`. A file whose presets in force name no group keeps a group of its own.

`subst: {pairs: [{rules.md: stub.md}]}` pairs one reference with its substitute. The mapping holds only `pairs` and optional `scope`; `pairs` is an ordered list of single-entry reference mappings and may be empty. `scope` is `document` when absent, or explicitly `document` or `run`. A list-shaped `subst`, unknown setting, wrong type or scope value fails with `E_INVALID_CONVERSION_METADATA`; duplicate YAML keys follow the frontmatter refusal. `default` uses document scope. A stub declaring substitution settings states run scope explicitly. [Selection](selection.md#the-substitution-mapping) owns activation, lexical paths, precedence and warnings. YAML splits a plain key at a colon followed by a space, so a side holding one is quoted, as `{"rules.md#Step 1: Setup": stub.md}`.

A `group` value or a `subst.pairs` entry that is not a single-entry mapping, a key that is not a string, a `group` depth outside `1` to `6`, a substitution side that is empty or not a string, a side the reference grammar refuses, and a side ending in a path separator each fail with `E_INVALID_CONVERSION_METADATA` at the entry. Duplicate normalized keys within one preset, a key naming its own value, a value naming no Markdown document, and a fragment-only key fail with `E_INVALID_USAGE`, exit 2. Other top-level fields are skill metadata and carry no conversion meaning.

`Epic: {choice: Lists its tasks in a Work Breakdown table.}` makes `Epic` an [alternative](glossary.md#sources) in the document's unnamed local choice group. Its string is the [choice line](glossary.md#sources), stating when to pick it. A named group uses `Codex: {choice: {group: harness, states: Run Codex.}}`: `group` names the local exclusive set and `states` supplies its choice line. The preset's separate `group` setting controls layout, as [Hierarchy](hierarchy.md#groups) states. [Selection](selection.md#presets-in-force) counts each choice group independently.

A choice group name is a nonblank printable single-line string. Trim surrounding whitespace and compare the complete name with Unicode case folding, preserving internal whitespace and punctuation. Commas, question marks, control characters and operator marks (`↳`, `⇉`, `⫽`, `¬`) are reserved. Slashes, backslashes, colons and hashes are literal name characters. The unnamed group has no textual identifier; a declared group named `unnamed` is an ordinary named group. Group names are local to one document and select no source or inherited preset.

A choice mapping holds exactly `group` and `states`, both valid strings, and its choice line is nonempty and holds no line break. Alternative names are nonblank complete title tokens without a comma and unique after trimming and Unicode case folding across the document. Matched names keep their declared spelling. Malformed choices, a `choice` in `default`, a preset whose trimmed name begins with `?`, and a preset holding both `choice` and `stub` fail with `E_INVALID_CONVERSION_METADATA` at the declaration. Ordinary preset-name grammar retains its rules.

`recorded: {stub: Reads the recorded review., subst: {scope: run, pairs: [{review.md: recorded-review.md}]}}` declares a [stub](glossary.md#sources). A malformed stub line, a `stub` in `default`, or a stub with document-scoped substitution settings fails with `E_INVALID_CONVERSION_METADATA`. A stub without substitution settings retains its role. [Selection](selection.md#presets-in-force) owns entry selection and inactive declarations.

Frontmatter counts toward the byte budgets and obeys the nesting budget independently of Markdown containers. It supplies no headings, links or rendered content.

The [two-axis source example](../example/local-choice-groups/README.md) separates choice groups from layout and trial material. Its [harness/profile declaration](../example/local-choice-groups/harness-profiles/workflow.md) uses application-defined group names and explicit links to each alternative's document. These names inspect no skill entry and imply no inherited settings.

The [shared-profile example](selection.md#shared-profile-binding) declares entry-owned run scope and shows which setting sections reach a dispatched child. [Preset inspection](../invocation.md#preset-listing) exposes declared scope before any selection or bundling.

## Imports

A preset reuses settings another preset declares by naming it in `imports`. The preset holding the list is the **receiving preset**; each entry names one **import target**:

```yaml
prosiform:
  default:
    level: judgement
    imports:
      - path: settings.md
        preset: strict
```

- **One preset by path and name.** `path` resolves from the directory of the document declaring the import, as a link's path does, through the rooted, no-follow access every source takes. An import is a declaration rather than a link, so no `subst` pair redirects it. `preset` is one complete name, trimmed and compared without case as a title tag's token is, never a list or a pattern, and it matches exactly one declaration of the target; a `default` the target does not declare is not there to name. A preset may import another preset of its own document.
- **Levels and substitutions only.** A target holds `levels`, `subst` pairs and `imports` of its own, and nothing else. A target stating `group`, `choice`, `stub`, `brief`, `level` or a `subst` `scope` is impure, and its import fails with `E_INVALID_CONVERSION_METADATA` at the import entry, naming the field. A path naming no declaring document, or a preset the target does not declare, fails with `E_TARGET_NOT_FOUND` there, the message naming the presets the target declares.
- **The receiver owns scope and every role.** Imported pairs serve at the scope the receiving preset's own `subst` states, `document` where it states none, and the receiving preset alone is an alternative, a stub, a brief, a layout member or a stage of a level. An import never widens a scope or gives a preset a role.
- **No body and no inheritance.** An import reads its target's frontmatter and selects the named preset: no heading, paragraph, link, other preset or `default` of the target comes with it, so an import contributes no body. A target a run bundles in its own right, as the entry or a linked document, the receiving document among them, is bundled as any source is. A receiving preset holds the imports it names and no others: an equally named preset of another document conveys nothing, and a linked, composed or dispatched document holds none of its referrer's imports.
- **Rule links and contracts stay authored.** An import moves where a setting is written and nothing more. The links a document writes to the rules it operates under, and the contracts it states for its reader, stay in that document as authored; an imported pair may route such a link to another document, as a pair written in place would, but never writes or removes one.

A bundling run captures a target, hashes it, counts it toward the `files`, `file-bytes` and `input-bytes` budgets and rechecks it before publication as every source is; a [preset listing](../invocation.md#preset-listing) reads its frontmatter alone, as it reads the listed document's. A chain of imports returning to a preset already on it fails with `E_IMPORT_CYCLE`. [Selection](selection.md#imported-settings) states how the imported settings take effect, and the [preset-imports example](../example/preset-imports/README.md) bundles an imported source beside its inline counterpart.

## The profile

Sources are parsed under one versioned grammar, `prosiform-markdown`, reported by `-v`. It is CommonMark with pipe tables and double-tilde strikethrough, and task-list markers are preserved as written rather than rendered as checkboxes.

Sources must be valid UTF-8 — a byte sequence that is not fails with `E_INVALID_ENCODING` rather than being decoded with replacement characters. One leading byte-order mark is tolerated and removed. `.md` and `.markdown` are recognized case-insensitively, and an entry naming any other suffix fails with `E_UNSUPPORTED_ENTRY_SUFFIX`.

Raw HTML in selected content is refused with `E_RAW_HTML`: the bundle is Markdown and nothing else, with one exception. A command block is a paragraph, on one line or several and wherever a paragraph may stand, whose inline content opens with `<big><pre>` and closes with `</pre></big>`, spelled exactly so. The links inside it are followed and rewritten as any paragraph's are, and the bundle emits the block in the form [Command blocks](bundles.md#command-blocks) states:

```markdown
<big><pre>
pf --out '[**&lt;folder&gt;**](terms.md#folder)' &#92;
  [**&lt;entry&gt;**](#entry)
</pre></big>
```

`<pre>` or `<big>` alone, a wrapper left unclosed in its paragraph and a wrapper carrying an attribute are raw HTML and refused. Constructs the profile does not support — footnotes, wiki links, heading attributes — are refused with `E_UNSUPPORTED_CONSTRUCT` where they would name a dependency or a section.

## Text that is not a source

Two things inside a source look like local Markdown and are not followed.

- A link written inside a code span, a fenced block or an indented block is an example. The one exception is a diagram's own link lines, which [References](references.md#diagram-links) covers.
- A bare path in prose is text. The run does not infer a dependency from it.

## Why a source is read whole

The run parses the complete file even when only one section was selected. It needs the heading index of the whole document to resolve a fragment, and the definitions of the whole document to resolve a reference-style link. What the file contains therefore fails the run only where the run needed it: an unselected sibling may carry a broken link, and the run passes.

A file can still fail for a reason that is about the file rather than about the selection — an unreadable encoding, or a nesting depth beyond the budget. That is reported as an inability to index the source safely.
