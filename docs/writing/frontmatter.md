# Frontmatter

The `prosiform` block a document opens with, field by field.

## Why

A document states its own settings, so they travel with it and read the same wherever a run starts. This page is the reference card for that block: each field's shape, its allowed values, and what a malformed one is refused for. What a field does in a run is on the page the card links.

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
  A document carrying `prosiform` is bundled where a link names it, as [Sources](sources.md#the-basics) states. An empty `prosiform: {}` declares and sets nothing.
- **Each key names a preset.**
  Every key in `prosiform` is a [**preset**](../glossary.md#sources) name, and its value is a mapping of that preset's fields. [Presets](presets.md) states which presets are in force for a link.
- **A preset holds seven fields.**
  Each is optional. The table names them, and a field outside them is refused.

| Field | Holds | Use |
| --- | --- | --- |
| [`group`](#group) | One pair of a layout group's name and a depth from `1` to `6` | [Hierarchy](hierarchy.md#the-basics) |
| [`subst`](#subst) | A mapping of ordered `pairs` and an optional `scope` | [Substitution](substitution.md) |
| [`choice`](#choice) | One line, or a mapping of `group` and `states` | [Choices](choices.md) |
| [`stub`](#stub) | One line | [Substitution](substitution.md#stubs) |
| [`brief`](#brief) | One fragment naming a heading of the same document | [Briefs](briefs.md) |
| [`level`](#level-and-levels) | One word naming a capability level | [Models](models.md) |
| [`levels`](#level-and-levels) | A mapping of each capability level to a model name | [Models](models.md#the-level-map) |

## In depth

### The block

The run finds the block by its delimiter lines alone:

- **The opener is the first line.**
  The block opens where the document's first physical line is exactly `---`. A byte-order mark may precede it. A blank line may not: a `---` beneath one is body content.
- **The closer is the next delimiter line.**
  The block closes at the next line that is exactly `---` or `...`. An opener with no closer is refused.
- **A delimiter is written bare.**
  An indented `---`, one carrying trailing spaces, and a TOML `+++` fence open no block. A document so written declares nothing.
- **The block is dropped from the body.**
  It supplies no heading, no link and no content to a bundle. A YAML example in a code block further down is content.

The block is one YAML 1.2 mapping, read under the Core schema:

- **The root is a mapping with string keys.**
  A root that is a list, a scalar or an explicit null is refused. Malformed YAML is refused even where the block holds no `prosiform` key.
- **Four YAML features are refused anywhere in the block.**
  They are a key written twice in one mapping, an alias, a merge key and a custom tag.
- **An empty block declares nothing.**
  So does a block holding comments alone, and a block with no `prosiform` key.
- **The block counts toward the budgets.**
  Its bytes count toward the byte budgets. Its nested collections are held to the `nesting` budget on their own count, apart from the Markdown body's. [Invocation](../../invocation.md#budgets) states the budgets.

The `prosiform` mapping holds presets and nothing else:

- **`prosiform` is a mapping with string keys.**
  A `prosiform` that is null, a scalar or a list is refused.
- **Each preset is a mapping.**
  A key whose value is anything else is refused. A field written directly under `prosiform` is read as a preset of that name, and refused for what it holds.
- **`default` is the preset always in force.**
  It may hold `group`, `subst`, `brief`, `level` and `levels`. It may hold neither `choice` nor `stub`.
- **A preset's name is its key.**
  A link's title selects it by that name, as [Presets](presets.md#title-grammar) states. A preset whose trimmed name begins with `?` is refused, because `?` opens a [pick token](choices.md#the-pick-token).
- **A budget is no field.**
  A preset key naming a budget is refused as an unknown field: `files`, `file-bytes`, `input-bytes`, `output-bytes`, `targets`, `links`, `nesting` or `depth`. A budget bounds a bundle, and the caller sets it.
- **A caller's option is no field.**
  A key naming the output folder, the diagnostics format, check mode, the version or the help is refused the same way.
- **`root` is refused by name.**
  It is refused directly under `prosiform` and within a preset, and the diagnostic names the field. [Sources](sources.md#the-basics) states where a link resolves from and what confines the run, so a declared root states nothing a run reads.
- **Other top-level fields mean nothing to a run.**
  `name`, `description`, `metadata` and any other field beside `prosiform` are neither read for settings nor published.

Every refusal on this page names the field or the YAML token at fault, and the line it stands on.

### `group`

```yaml
default:
  group: {modes: 1}
```

- **Shape.**
  One mapping holding exactly one entry: a name and a depth.
- **The name.**
  A string of printable characters on one line, holding neither `:` nor `/`. It carries at least one character other than a hyphen, an underscore or whitespace, since the name's words head the [**layout group**](../glossary.md#selection-and-arrangement).
- **The depth.**
  An integer from `1` to `6`. A string such as `"2"`, a boolean and a decimal such as `2.0` are refused.
- **Refused.**
  A value that is no mapping, a mapping of two entries such as `{rules: 2, checks: 2}`, and a key that is no string such as `{3: 1}`.

[Hierarchy](hierarchy.md#where-a-group-stands) states what the pair does, and [Presets](presets.md#group-pairs) which pair a link puts in force.

### `subst`

```yaml
checks:
  subst:
    scope: document
    pairs:
      - rules.md: strict-rules.md
      - "rules.md#Step 1: Setup": stub.md
```

- **Shape.**
  A mapping holding `pairs`, and optionally `scope`. Any other key is refused, and so is a `subst` written as a list.
- **`pairs`.**
  Required. An ordered list, which may be empty. Each entry is a mapping of exactly one key to one value.
- **A side.**
  The key and the value are each a nonempty string written as a link's destination is: a path, a path with a fragment, or for the value a fragment alone. A side carries no scheme and no authority, and does not end in a path separator.
- **Quoting.**
  YAML splits a plain key at a colon followed by a space, so a side holding one is quoted, as the second pair above is.
- **`scope`.**
  `document` or `run`. An absent `scope` is `document`.
- **`scope` by preset.**
  `default` takes `document` alone. A preset holding `stub` writes `scope: run` wherever it holds `subst`.

Four pairs are refused for what they map, as invalid usage:

- A key naming the identity another key of the same preset names, as `rules.md` and `./rules.md` do.
- A key naming its own value.
- A value naming no Markdown document.
- A key that is a fragment alone.

[Substitution](substitution.md) states what a pair does and what each substitution scope reaches.

### `choice`

```yaml
Epic:
  choice: Lists its tasks in a Work Breakdown table.
Codex:
  choice: {group: harness, states: Run Codex.}
```

- **Shape.**
  Either one string, or a mapping holding exactly `group` and `states`. A preset holding `choice` is an [**alternative**](../glossary.md#sources).
- **The string form.**
  One nonempty line: the alternative's [**choice line**](../glossary.md#sources). The alternative belongs to the document's unnamed choice group.
- **The mapping form.**
  `states` is the choice line, one nonempty line. `group` is a choice group name, whose grammar [Choices](choices.md#choice-groups) states. Both are strings, and a third key is refused.
- **The alternative's name.**
  Its preset key holds no comma and is not blank. Two alternatives of one document may not share a name once each is trimmed and case-folded, even in different choice groups. A matched name keeps the spelling its declaration gives it.
- **Refused beside it.**
  A `choice` in `default`, and a `choice` in a preset that also holds `stub`.

The preset's own `group` field keeps its layout meaning beside `choice`. [Choices](choices.md) states how an alternative is selected.

### `stub`

```yaml
recorded:
  stub: Reads the recorded review.
  subst: {scope: run, pairs: [{review.md: recorded-review.md}]}
```

- **Shape.**
  One nonempty string holding no line break. It states what the [**stub**](../glossary.md#sources) stands in for.
- **With `subst`.**
  The `subst` beside it states `scope: run`. An absent `scope`, and `scope: document`, are refused there.
- **Without `subst`.**
  The preset is still a stub.
- **Refused beside it.**
  A `stub` in `default`, and a `stub` in a preset that also holds `choice`.

[Substitution](substitution.md#stubs) states who selects a stub and what its pairs reach.

### `brief`

```yaml
default:
  brief: "#given"
```

- **Shape.**
  One string holding a fragment alone: `#` and a heading's text or slug. YAML reads a bare `#` as a comment, so the value is quoted.
- **Refused.**
  A value that is no string, one holding a line break, `#` alone, and a value naming a document, as `other.md#given` does. A [**brief**](../glossary.md#sources) is a section of the document declaring it.
- **Checked later.**
  Whether the fragment names a heading the document carries is checked where a dispatch carries the brief, as [Briefs](briefs.md#what-is-refused) states.

### `level` and `levels`

```yaml
default:
  level: judgement
  levels: {retrieval: haiku, judgement: opus}
```

- **`level`.**
  One nonempty string holding no line break: the capability [**level**](../glossary.md#sources) the document's work needs. The word is the workflow's own choice.
- **`levels`.**
  A mapping of each capability level to a model name. Every key and every value is a nonempty string holding no line break. The mapping may be empty.
- **Refused.**
  A `level` that is no such string. A `levels` that is no mapping, or that holds a key or a value that is no such string.

[Models](models.md#the-level-map) states which `levels` a run reads, and where a `level` is refused for standing on the run's entry.

## What is refused

Each row is refused where the field is declared, whether or not a link selects its preset.

| Situation | Code | What to change |
| --- | --- | --- |
| The block's opener has no closer | `E_UNTERMINATED_FRONTMATTER` | Close the block with a line of `---`. |
| The block is malformed YAML, or its root is no mapping | `E_INVALID_FRONTMATTER` | Write one YAML mapping between the delimiters. |
| The block holds a repeated key, an alias, a merge key or a custom tag | `E_INVALID_FRONTMATTER` | Write each key once, and each value in place. |
| `prosiform` is no mapping, or holds a key that is no string | `E_INVALID_CONVERSION_METADATA` | Write `prosiform` as a mapping of preset names. |
| A key of `prosiform` holds a value that is no mapping | `E_INVALID_CONVERSION_METADATA` | Write the field inside a preset, such as `default`. |
| A preset holds a field outside the seven, a budget or a caller's option among them | `E_INVALID_CONVERSION_METADATA` | Remove the field. Give a budget or an option on the command line. |
| `root` is declared, under `prosiform` or within a preset | `E_INVALID_CONVERSION_METADATA` | Remove the field. |
| A preset's trimmed name begins with `?` | `E_INVALID_CONVERSION_METADATA` | Rename the preset. |
| `group` is no single pair, its name is malformed, or its depth is no integer from `1` to `6` | `E_INVALID_CONVERSION_METADATA` | Write one pair, as `{modes: 1}`. |
| `subst` is no mapping, lacks `pairs`, holds an unknown key or an unknown `scope` | `E_INVALID_CONVERSION_METADATA` | Write `{pairs: [...]}`, with `scope` as `document` or `run`. |
| A `subst` pair is no single entry, or a side is empty, no string, remote, or ends in a path separator | `E_INVALID_CONVERSION_METADATA` | Write each pair as `{rules.md: stub.md}`. |
| `default` states `scope: run`, or a stub's `subst` does not | `E_INVALID_CONVERSION_METADATA` | State `scope: run` in a stub and in no `default`. |
| One preset maps one key twice, maps a key to itself, maps to no Markdown document, or keys a fragment alone | `E_INVALID_USAGE` | Name one document or section as each key, and a Markdown document as its substitute. |
| `choice` is empty, holds a line break, or is a mapping without exactly `group` and `states` | `E_INVALID_CONVERSION_METADATA` | Write one line, or `{group: ..., states: ...}`. |
| A choice group name is blank or holds a reserved character | `E_INVALID_CONVERSION_METADATA` | Rename the choice group. |
| An alternative's name holds a comma, or repeats another alternative's name | `E_INVALID_CONVERSION_METADATA` | Give each alternative a distinct name with no comma. |
| `stub` is empty or holds a line break | `E_INVALID_CONVERSION_METADATA` | State in one line what the stub stands in for. |
| `choice` or `stub` stands in `default`, or both stand in one preset | `E_INVALID_CONVERSION_METADATA` | Write each in a named preset of its own. |
| `brief` is no fragment of its own document | `E_INVALID_CONVERSION_METADATA` | Write `#` and a heading of the same document, quoted. |
| `level` or `levels` is malformed | `E_INVALID_CONVERSION_METADATA` | Write `level` as one word, and `levels` as a mapping of words to model names. |
| The block's collections nest past the `nesting` budget | `E_RESOURCE_LIMIT` | Flatten the block, or raise the budget. |

## Contract

The design states the block in [Frontmatter policy](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#frontmatter-policy), the fields in [Conversion metadata](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#conversion-metadata), and the refusals in [Metadata failures](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#metadata-failures). These fixtures hold a build to them:

- **The block.**
  The fixtures under [`fixtures/frontmatter`](../../fixtures/frontmatter), among them [dot-terminated](../../fixtures/frontmatter/dot-terminated), [leading-blank-line](../../fixtures/frontmatter/leading-blank-line), [unterminated-block](../../fixtures/frontmatter/unterminated-block) and [invalid-yaml](../../fixtures/frontmatter/invalid-yaml).
- **Presets and unknown fields.**
  [a-preset-key-holds-a-mapping](../../fixtures/inclusion/a-preset-key-holds-a-mapping), [a-preset-key-holding-a-scalar-is-refused](../../fixtures/inclusion/a-preset-key-holding-a-scalar-is-refused), [an-unknown-prosiform-key-fails](../../fixtures/frontmatter/an-unknown-prosiform-key-fails), [a-declared-root-is-refused](../../fixtures/inclusion/a-declared-root-is-refused) and [a-metadata-field-carries-no-conversion-meaning](../../fixtures/frontmatter/a-metadata-field-carries-no-conversion-meaning).
- **`group`.**
  [a-malformed-group-entry-is-refused](../../fixtures/inclusion/a-malformed-group-entry-is-refused), [a-group-entry-keyed-by-a-number-is-refused](../../fixtures/inclusion/a-group-entry-keyed-by-a-number-is-refused) and [a-group-name-carrying-no-word-fails](../../fixtures/grouping/a-group-name-carrying-no-word-fails).
- **`subst`.**
  The `shape-` fixtures under [`fixtures/run-substitution-refusals`](../../fixtures/run-substitution-refusals), with [a-subst-entry-is-a-colon-pair](../../fixtures/inclusion/a-subst-entry-is-a-colon-pair), [a-folder-subst-is-refused](../../fixtures/inclusion/a-folder-subst-is-refused), [a-duplicate-subst-entry-is-refused](../../fixtures/inclusion/a-duplicate-subst-entry-is-refused) and [a-section-only-subst-key-is-refused](../../fixtures/inclusion/a-section-only-subst-key-is-refused).
- **`choice`.**
  [a-choice-in-default-fails](../../fixtures/frontmatter/a-choice-in-default-fails), [a-choice-mapping-with-extra-field-is-refused](../../fixtures/choice-groups/a-choice-mapping-with-extra-field-is-refused), [a-comma-bearing-alternative-name-is-refused](../../fixtures/choice-groups/a-comma-bearing-alternative-name-is-refused), [duplicate-normalized-alternative-names-are-refused](../../fixtures/choice-groups/duplicate-normalized-alternative-names-are-refused) and [a-preset-named-the-pick-token-fails](../../fixtures/frontmatter/a-preset-named-the-pick-token-fails).
- **`stub`.**
  [a-stub-in-default-fails](../../fixtures/frontmatter/a-stub-in-default-fails), [a-stub-beside-a-choice-fails](../../fixtures/frontmatter/a-stub-beside-a-choice-fails), [stub-omitted-scope](../../fixtures/run-substitution-refusals/stub-omitted-scope) and [shape-trial-without-substitution](../../fixtures/run-substitution-scope/shape-trial-without-substitution).
- **`level` and `levels`.**
  [a-malformed-level-fails](../../fixtures/frontmatter/a-malformed-level-fails) and [a-malformed-levels-fails](../../fixtures/frontmatter/a-malformed-levels-fails).

## Next

[Invocation](../../invocation.md)
