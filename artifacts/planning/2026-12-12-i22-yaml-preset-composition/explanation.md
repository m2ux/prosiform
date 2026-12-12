# Explain a preset

`pf --explain-preset PRESET DOC` reads one plain Markdown document's frontmatter and resolves the exact authored preset key, including case and whitespace. `--explain-preset=-name` passes a name beginning with a hyphen. An explicitly declared `default` is inspectable. A missing preset reports `E_TARGET_NOT_FOUND`. Decode document-wide declaration shape, then resolve and validate only the requested local preset's composition. A broken import belonging only to another preset stays unread.

The command accepts diagnostic and budget options. Repeating the option, supplying a fragment or link, or combining it with other informational modes or bundling options is `E_INVALID_USAGE`. Check combinations before routing the command to another output handler. It writes bounded JSON with a trailing line feed. Scope and budget failures leave standard output empty. The command reports one composed local preset before default layering or activation in a run.

## Output

- `document` is the canonical root-relative Markdown path. `preset` is the authored local key.
- `matches` is an array of selector groups in first-visit depth-first order. The importer and selector position identify each group. Within it, `presets` follows YAML declaration order. A group reached through a different importer is a separate row. A selector on one reached declaration appears once even if more than one path reaches that declaration. Paths in `declared.file` and `target` are canonical root-relative paths.
- `fields` is an array of composed values in preset field order. List distinct map and pair entries in their effective order. Each row has `field`, `value` and `origins`. A `levels` row also has `key`, for its capability level. Layout `group` is `{name, depth}`, `choice` is `{group, states}` with a null unnamed group, and a `subst.pairs` value is `{key, substitute}` using the resolver's root-relative identities. Briefs, stubs, levels, model names and explicit `subst.scope` are strings. Emit effective document scope with empty origins when pairs exist and no source states scope. Sort distinct physical origins by canonical path, line and column, as for composition diagnostics. The `imports` directive is represented by `matches`.

## Nested diamond specimen

`review.md`

```markdown
---
prosiform:
  review:
    imports:
      - from: presets/shared.yaml
        presets: ['view-*']
---
# Review
```

`presets/shared.yaml`

```yaml
view-a:
  imports:
    - from: leaf.yaml
      presets: ['shared-*']
view-b:
  imports:
    - from: leaf.yaml
      presets: ['shared-*']
```

`presets/leaf.yaml`

```yaml
shared-capability:
  level: judgement
```

Expected JSON for `pf --explain-preset review review.md`. The two selector groups that reach the leaf are visible and the field declaration appears once.

```json
{
  "document": "review.md",
  "preset": "review",
  "matches": [
    {
      "declared": {
        "file": "review.md",
        "preset": "review"
      },
      "selector": {
        "text": "view-*",
        "line": 6,
        "column": 19
      },
      "target": "presets/shared.yaml",
      "presets": [
        "view-a",
        "view-b"
      ]
    },
    {
      "declared": {
        "file": "presets/shared.yaml",
        "preset": "view-a"
      },
      "selector": {
        "text": "shared-*",
        "line": 4,
        "column": 17
      },
      "target": "presets/leaf.yaml",
      "presets": [
        "shared-capability"
      ]
    },
    {
      "declared": {
        "file": "presets/shared.yaml",
        "preset": "view-b"
      },
      "selector": {
        "text": "shared-*",
        "line": 8,
        "column": 17
      },
      "target": "presets/leaf.yaml",
      "presets": [
        "shared-capability"
      ]
    }
  ],
  "fields": [
    {
      "field": "level",
      "value": "judgement",
      "origins": [
        {
          "file": "presets/leaf.yaml",
          "preset": "shared-capability",
          "line": 2,
          "column": 3
        }
      ]
    }
  ]
}
```
