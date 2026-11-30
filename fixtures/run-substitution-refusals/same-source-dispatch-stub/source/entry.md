---
prosiform:
  fixture:
    choice: {group: profile, states: Fixture configuration}
    subst: {scope: run, pairs: [{settings.md: fixture.md}]}
  recorded:
    stub: Public recorded configuration
    subst: {scope: run, pairs: [{settings.md: production.md}]}
---
# Entry

## Root

Dispatch [⇉ Child](entry.md#child "recorded").

## Child

Read [board](settings.md#board).
