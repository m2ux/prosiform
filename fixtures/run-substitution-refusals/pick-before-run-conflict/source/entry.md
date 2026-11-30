---
prosiform:
  one:
    subst: {scope: run, pairs: [{settings.md: fixture.md}]}
  two:
    subst: {scope: run, pairs: [{settings.md: production.md}]}
  alpha:
    choice: {group: profile, states: Alpha profile}
    subst: {scope: run, pairs: []}
  beta:
    choice: {group: profile, states: Beta profile}
    subst: {scope: run, pairs: []}
---
# Entry

Read [board](settings.md#board).
