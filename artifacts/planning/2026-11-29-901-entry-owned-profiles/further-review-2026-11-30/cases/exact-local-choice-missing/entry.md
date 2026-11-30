---
prosiform:
  fixture:
    choice: {group: profile, states: Fixture}
    subst: {scope: run, pairs: [{settings.md: fixture.md}]}
  production:
    choice: {group: profile, states: Production}
    subst: {scope: run, pairs: [{settings.md: production.md}]}
  a:
    choice: {group: detail, states: Local A}
    subst: {pairs: [{settings.md#board: a.md#board}]}
  b:
    choice: {group: detail, states: Local B}
    subst: {pairs: [{settings.md#board: b.md#board}]}
---
# Entry

Read [board](settings.md#board).
