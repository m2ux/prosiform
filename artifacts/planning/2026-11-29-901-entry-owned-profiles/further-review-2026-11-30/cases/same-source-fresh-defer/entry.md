---
prosiform:
  fixture:
    choice: {group: profile, states: Fixture}
    subst: {scope: run, pairs: [{settings.md: fixture.md}]}
  production:
    choice: {group: profile, states: Production}
    subst: {scope: run, pairs: [{settings.md: production.md}]}
---
# Entry

## Root

Continue [¬ Child](entry.md#child "production").

## Child

Read [board](settings.md#board).
