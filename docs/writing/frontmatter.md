# Frontmatter

The `prosiform` block a document opens with, field by field.

## Why

A document states its own settings, so they travel with it and read the same wherever a run starts.

## The basics

[**Frontmatter**](../glossary.md#sources) is the YAML block a document opens with. Its `prosiform` mapping holds the document's settings:

```yaml
---
name: artifact-rules
prosiform:
  default:
    group: {artifacts: 2}
  checks:
    subst: {pairs: [{rules.md: stub-rules.md}]}
---
```

- **The mapping declares the document.**
  A document carrying `prosiform` is bundled where a link names it ([Sources](sources.md#the-basics)). An empty `prosiform: {}` declares and sets nothing.
- **Each key names a preset.**
  Every key in `prosiform` is a [**preset**](../glossary.md#sources) name, and its value is a mapping of that preset's fields ([Presets](presets.md)).
- **Every field of a preset is optional.**
  A field the table does not list is refused. Each row links the page stating what its field does.

| Field | Holds | Use |
| --- | --- | --- |
| [`group`](#group) | A layout group's name and a depth from `1` to `6` | [Hierarchy](hierarchy.md#the-basics) |
| [`subst`](#subst) | Ordered `pairs` and an optional `scope` | [Substitution](substitution.md) |
| [`data`](#data) | Ordered `files` and an optional `scope` | [References](references.md#structured-values) |
| [`choice`](#choice) | One line, or a mapping of `group` and `states` | [Choices](choices.md) |
| [`stub`](#stub) | One line | [Substitution](substitution.md#stubs) |
| [`brief`](#brief) | A fragment naming a heading of the same document | [Briefs](briefs.md) |
| [`level`](#level-and-levels) | A capability level's name | [Models](models.md) |
| [`levels`](#level-and-levels) | Each capability level's model name | [Models](models.md#the-level-map) |
| [`use`](#use) | A list of file-to-selector mappings | [Presets](presets.md#shared-settings) |

## In depth

### The block

- **Opener.**
  The document's first physical line, exactly `---`. A byte-order mark may precede it. A `---` beneath a blank line is body content.
- **Closer.**
  The next line that is exactly `---` or `...`.
- **Bare delimiters.**
  An indented `---`, one carrying trailing spaces, and a TOML `+++` fence open no block, and the document declares nothing.
- **Content.**
  One YAML 1.2 mapping with string keys, read under the Core schema.
- **Declaring nothing.**
  An empty block, a block of comments alone, and a block with no `prosiform` key.
- **In the bundle.**
  The block supplies no heading, link or content. A YAML example in a code block further down is content.
- **Budgets.**
  Its bytes count toward the byte budgets. Its nested collections are held to the `nesting` budget on their own count, apart from the Markdown body's ([Invocation](../../invocation.md#budgets)).
- **Other top-level fields.**
  `name`, `description`, `metadata` and any other field beside `prosiform` are neither read for settings nor published.
- **`prosiform`.**
  A field written directly under it is read as a preset of that name, and refused for what it holds.
- **Preset names.**
  No name begins with `?`, which opens a [pick token](choices.md#the-pick-token).
- **Budgets and options.**
  A key naming a [budget](../../invocation.md#budgets) is an unknown field. So is one naming the output folder, the diagnostics format, check mode, the version or the help.

Every refusal here names the field or the YAML token at fault, and its line.

### `group`

- The name is a one-line string of printable characters holding neither `:` nor `/`. It carries a character other than a hyphen, an underscore or whitespace, since its words head the [**layout group**](../glossary.md#selection-and-arrangement).
- The depth is an integer: a string such as `"2"`, a boolean and a decimal such as `2.0` are none.
- A mapping of two entries, as `{rules: 2, checks: 2}`, and a key that is no string, as `{3: 1}`, are no pair.

### `subst`

```yaml
checks:
  subst:
    scope: document
    pairs:
      - rules.md: strict-rules.md
      - "rules.md#Step 1: Setup": stub.md
```

- `pairs` is required: an ordered list, possibly empty, of mappings of exactly one key to one value. `scope` is the one other key.
- Each side is a nonempty string written as a link's destination is: a path, a path with a fragment, or for the value a fragment alone.
- A side holding a colon followed by a space is quoted, since YAML splits a plain key there.
- `scope` is `document` or `run`, and `document` when absent.
- Two keys of one preset may not name one identity, as `rules.md` and `./rules.md` do.

### `data`

List distinct local YAML and JSON paths in a nonempty `files` list. Paths resolve from the file declaring them and carry neither a query nor a fragment.

`scope` defaults to `document`, which grants eligibility to the declaring preset's document. A named entry preset can use `scope: run` to grant eligibility throughout the run.

A declaration grants eligibility. A [data pointer](references.md#structured-values) selects the value to read. [Substitution](substitution.md#structured-data) explains how pairs redirect a selection.

### `choice`

```yaml
Epic:
  choice: Lists its tasks in a Work Breakdown table.
Codex:
  choice: {group: harness, states: Run Codex.}
```

- The string, or `states`, is the [**choice line**](../glossary.md#sources) of an [**alternative**](../glossary.md#sources): one nonempty line.
- The string form joins the document's unnamed choice group. `group` is a string naming a choice group, by the name grammar [Choices](choices.md#choice-groups) states.
- The alternative's name is its preset key, and a matched name keeps its declared spelling.
- The preset's own `group` field keeps its layout meaning beside `choice`.

### `stub`

```yaml
recorded:
  stub: Reads the recorded review.
  subst: {scope: run, pairs: [{review.md: recorded-review.md}]}
```

- The line states what the [**stub**](../glossary.md#sources) stands in for.
- A preset holding `stub` and no `subst` is still a stub.

### `brief`

- The fragment is `#` and a heading's text or slug, quoted as `"#given"`, since YAML reads a bare `#` as a comment.
- A [**brief**](../glossary.md#sources) is a section of the Markdown document whose effective preset carries the fragment.
- Whether the fragment names a heading its document carries is checked where a dispatch carries the brief ([Briefs](briefs.md#what-is-refused)).

### `level` and `levels`

- `level` is the capability [**level**](../glossary.md#sources) the document's work needs, in a word the workflow chooses, as `level: judgement`.
- `levels` may be empty, and reads as `levels: {retrieval: haiku, judgement: opus}`. Each key, each value and a `level` is a nonempty string holding no line break.

### `use`

Each entry maps a settings file to a nonempty list of selectors. The file and each selector are nonempty strings on one line. The list of entries may be empty. [Shared settings](presets.md#shared-settings) covers how YAML presets compose into Markdown.

## What is refused

Field shape is checked at its declaration. Restrictions on a receiving Markdown preset apply to its effective fields.

| Situation | Code | What to change |
| --- | --- | --- |
| The block's opener has no closer | `E_UNTERMINATED_FRONTMATTER` | Close the block with `---`. |
| The block is malformed YAML, even with no `prosiform` key, or its root is a list, a scalar or an explicit null | `E_INVALID_FRONTMATTER` | Write one YAML mapping. |
| The block holds, anywhere, a key written twice in one mapping, an alias, a merge key or a custom tag | `E_INVALID_FRONTMATTER` | Write each key once, each value in place. |
| `prosiform` is null, a scalar or a list, or holds a key that is no string | `E_INVALID_CONVERSION_METADATA` | Write a mapping of preset names. |
| A key of `prosiform` holds a value that is no mapping | `E_INVALID_CONVERSION_METADATA` | Write the field inside a preset. |
| A preset holds a field outside those [The basics](#the-basics) lists, a budget or a caller's option among them | `E_INVALID_CONVERSION_METADATA` | Remove it. Budgets and options go on the command line. |
| `use` has the wrong shape | `E_INVALID_CONVERSION_METADATA` | Write a list with one settings file and a nonempty selector list per entry. |
| A settings file's root or a named preset is not a mapping | `E_INVALID_CONVERSION_METADATA` | Write one mapping of preset names to settings mappings. |
| `root` is declared, under `prosiform` or within a preset | `E_INVALID_CONVERSION_METADATA` | Remove it. |
| A preset's trimmed name begins with `?` | `E_INVALID_CONVERSION_METADATA` | Rename it. |
| `group` is no mapping of one pair, its name is malformed, or its depth is no integer from `1` to `6` | `E_INVALID_CONVERSION_METADATA` | Write one pair, as `{modes: 1}`. |
| `subst` is a list or no mapping, lacks `pairs`, holds an unknown key or an unknown `scope` | `E_INVALID_CONVERSION_METADATA` | Write `{pairs: [...]}` and a valid `scope`. |
| A `subst` pair is no single entry, or a side is empty, no string, carries a scheme or an authority, or ends in a path separator | `E_INVALID_CONVERSION_METADATA` | Write each pair as `{rules.md: stub.md}`. |
| `default` has run substitution scope, or a stub's effective substitution settings lack explicit run scope | `E_INVALID_CONVERSION_METADATA` | Give the stub run scope. Put run scope in a named preset. |
| One preset maps one key twice, maps a key to itself, keys a fragment alone, or names an incompatible substitute | `E_INVALID_USAGE` | Follow [Substitution](substitution.md#lookup-order) for allowed keys and substitutes. |
| `choice` is empty, holds a line break, or is a mapping without exactly the strings `group` and `states` | `E_INVALID_CONVERSION_METADATA` | Write one line, or `{group: ..., states: ...}`. |
| A choice group name is blank or holds a reserved character | `E_INVALID_CONVERSION_METADATA` | Rename it. |
| An alternative's name is blank, holds a comma, or repeats another's in its document once trimmed and case-folded, even across choice groups | `E_INVALID_CONVERSION_METADATA` | Give each a distinct name with no comma. |
| `stub` is no string, is empty or holds a line break | `E_INVALID_CONVERSION_METADATA` | Write one line. |
| The effective `default` has a choice or stub, or one declaration states both | `E_INVALID_CONVERSION_METADATA` | Give each role a named preset of its own. |
| `brief` is no string, holds a line break, is `#` alone, or names a document, as `other.md#given` | `E_INVALID_CONVERSION_METADATA` | Write `#` and a heading of the same document. |
| `level` is no such string, or `levels` is no mapping of such strings | `E_INVALID_CONVERSION_METADATA` | Write one word, and a mapping of words to model names. |
| The block's collections nest past the `nesting` budget | `E_RESOURCE_LIMIT` | Flatten the block, or raise the budget. |

## Contract

The design states these rules in [Frontmatter policy](../design.md#frontmatter-policy), [Conversion metadata](../design.md#conversion-metadata) and [Metadata failures](../design.md#metadata-failures). These fixtures hold a build to them:
[`fixtures/frontmatter`](../../fixtures/frontmatter),
[dot-terminated](../../fixtures/frontmatter/dot-terminated),
[leading-blank-line](../../fixtures/frontmatter/leading-blank-line),
[unterminated-block](../../fixtures/frontmatter/unterminated-block),
[invalid-yaml](../../fixtures/frontmatter/invalid-yaml),
[a-preset-key-holds-a-mapping](../../fixtures/inclusion/a-preset-key-holds-a-mapping),
[a-preset-key-holding-a-scalar-is-refused](../../fixtures/inclusion/a-preset-key-holding-a-scalar-is-refused),
[an-unknown-prosiform-key-fails](../../fixtures/frontmatter/an-unknown-prosiform-key-fails),
[a-declared-root-is-refused](../../fixtures/inclusion/a-declared-root-is-refused),
[a-metadata-field-carries-no-conversion-meaning](../../fixtures/frontmatter/a-metadata-field-carries-no-conversion-meaning),
[a-malformed-group-entry-is-refused](../../fixtures/inclusion/a-malformed-group-entry-is-refused),
[a-group-entry-keyed-by-a-number-is-refused](../../fixtures/inclusion/a-group-entry-keyed-by-a-number-is-refused),
[a-group-name-carrying-no-word-fails](../../fixtures/grouping/a-group-name-carrying-no-word-fails),
[`fixtures/run-substitution-refusals`](../../fixtures/run-substitution-refusals),
[a-subst-entry-is-a-colon-pair](../../fixtures/inclusion/a-subst-entry-is-a-colon-pair),
[a-folder-subst-is-refused](../../fixtures/inclusion/a-folder-subst-is-refused),
[a-duplicate-subst-entry-is-refused](../../fixtures/inclusion/a-duplicate-subst-entry-is-refused),
[a-section-only-subst-key-is-refused](../../fixtures/inclusion/a-section-only-subst-key-is-refused),
[a-choice-in-default-fails](../../fixtures/frontmatter/a-choice-in-default-fails),
[a-choice-mapping-with-extra-field-is-refused](../../fixtures/choice-groups/a-choice-mapping-with-extra-field-is-refused),
[a-comma-bearing-alternative-name-is-refused](../../fixtures/choice-groups/a-comma-bearing-alternative-name-is-refused),
[duplicate-normalized-alternative-names-are-refused](../../fixtures/choice-groups/duplicate-normalized-alternative-names-are-refused),
[a-preset-named-the-pick-token-fails](../../fixtures/frontmatter/a-preset-named-the-pick-token-fails),
[a-stub-in-default-fails](../../fixtures/frontmatter/a-stub-in-default-fails),
[a-stub-beside-a-choice-fails](../../fixtures/frontmatter/a-stub-beside-a-choice-fails),
[stub-omitted-scope](../../fixtures/run-substitution-refusals/stub-omitted-scope),
[shape-trial-without-substitution](../../fixtures/run-substitution-scope/shape-trial-without-substitution),
[a-malformed-level-fails](../../fixtures/frontmatter/a-malformed-level-fails),
and [a-malformed-levels-fails](../../fixtures/frontmatter/a-malformed-levels-fails).

## Next

[Invocation](../../invocation.md)
