---
prosiform:
  trial:
    stub: Recorded input
    subst: {scope: run, pairs: [{settings.md: fixture.md}]}
  a:
    choice: {group: detail, states: Local A}
    subst: {pairs: [{settings.md#board: a.md#board}]}
  b:
    choice: {group: detail, states: Local B}
    subst: {pairs: [{settings.md#board: b.md#board}]}
---
# Entry

Read [board](settings.md#board).
