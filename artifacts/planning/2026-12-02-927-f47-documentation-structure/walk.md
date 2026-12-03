# [F47] Documentation Structure: The Walk

> Taken 2026-12-03 at `f47-documentation-structure` [`4f5508fbd`](https://github.com/m2ux/prosiform/tree/4f5508fbdab9ad7ab5b2aca882c444f674483cba/docs).

A fresh agent was given the path of `docs/README.md` and one task: write a three-file skill carrying one dispatch, and bundle it. It was told to open only pages it reached by links from that page, and to read no source, test, fixture or example. It was given the command line that starts the installed build, and nothing else about `pf`.

## Pages Opened

| Order | Page | Rung |
| --- | --- | --- |
| 1 | `docs/README.md` | The map |
| 2 | `docs/getting-started.md` | 1 |
| 3 | `docs/writing/dispatch.md` | 3 |

It opened no page of rung 4, 5 or 6 and no file outside the documentation.

## The Skill It Wrote

`SKILL.md`:

```markdown
---
name: release-notes
description: Write the release notes for a tagged version.
prosiform: {}
---

# Release Notes

Write the release notes for a tagged version.

1. Collect the merged changes: [⇉ survey](survey.md).
2. Write one entry for each change, held to the [style](style.md).
3. Report the finished notes.
```

`survey.md`:

```markdown
---
prosiform: {}
---

# Survey

1. List every change merged since the previous tag.
2. Drop each change that alters no behaviour a user sees.
3. Return the remaining changes, one line each.
```

`style.md`:

```markdown
---
prosiform: {}
---

# Style

## Voice

Each entry states what a user can now do, in the present tense.

## Length

Each entry is one sentence.
```

## The Run

`pf SKILL.md`, from the skill's folder, exits `0` and prints nothing.

```text
.:
SKILL.bundles
SKILL.md
style.md
survey.md

./SKILL.bundles:
SKILL.bundle.md
survey.bundle.md
```

`SKILL.bundles/SKILL.bundle.md` opens:

```markdown
# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Release Notes](#release-notes) next.

# Release Notes

Write the release notes for a tagged version.

1. Collect the merged changes: [⇉ survey](survey.bundle.md).
2. Write one entry for each change, held to the [style](#style).
```

`SKILL.bundles/survey.bundle.md` is the dispatched file's bundle, nine lines, opening on the same heading and holding `Survey` alone.

## What the Reader Found Unclear

None of these stopped the task.

- **Rungs in the map.** Only the Start here table has a Rung column. For rungs 3 to 6 the rung is read from the section heading.
- **A link to a file that declares nothing.** Getting Started sends the reader to Sources for what happens to it, so a rung 1 reader does not learn whether it is an error.
- **Typing the mark.** Getting Started names `⇉` and gives no way to enter the character.
- **Later-rung terms on Dispatch.** Its basics link presets, pick tokens and briefs, and its panel uses sub-folders whose bundle paths Bundles explains on rung 5.
