---
prosiform:
  fixture:
    choice: {group: profile, states: Fixture configuration}
    subst: {scope: run, pairs: [{settings.md: fixture.md}]}
  production:
    choice: {group: profile, states: Production configuration}
    subst: {scope: run, pairs: [{settings.md: production.md}]}
  draft:
    subst: {pairs: [{settings.md: production.md}]}
---
# Entry

## Root

Dispatch [⇉ Child](entry.md#child "draft").

## Child

Read [board](settings.md#board).
