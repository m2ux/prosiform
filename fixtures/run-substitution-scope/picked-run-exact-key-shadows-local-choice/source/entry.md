---
prosiform:
  fixture:
    choice: {group: profile, states: Fixture}
    subst: {scope: run, pairs: [{settings.md#board: fixture.md#board}]}
  production:
    choice: {group: profile, states: Production}
    subst: {scope: run, pairs: [{settings.md#board: production.md#board}]}
  a:
    choice: {group: detail, states: Local A}
    subst: {pairs: [{settings.md: a.md}]}
  b:
    choice: {group: detail, states: Local B}
    subst: {pairs: [{settings.md: b.md}]}
---
# Entry

Read [board](settings.md#board).
