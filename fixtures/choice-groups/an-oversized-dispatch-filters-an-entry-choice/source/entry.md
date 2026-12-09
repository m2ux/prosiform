---
prosiform:
  alpha:
    choice: {group: profile, states: Use the short profile.}
    subst: {scope: run, pairs: [{body.txt: short.md}]}
  beta:
    choice: {group: profile, states: Use the long profile.}
    subst: {scope: run, pairs: [{body.txt: long.md}]}
---
# Entry

Read [→ Stage](stage.md).
