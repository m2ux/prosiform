---
prosiform:
  trial:
    stub: Recorded input
    subst: [{settings.md: fixture.md}]
  a:
    choice: {group: detail, states: Local A}
    subst: [{settings.md#board: a.md#board}]
  b:
    choice: {group: detail, states: Local B}
    subst: [{settings.md#board: b.md#board}]
---
# Entry

Read [board](settings.md#board).
