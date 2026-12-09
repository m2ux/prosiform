---
prosiform:
  alpha:
    choice: {group: profile, states: Use alpha.}
    subst: {scope: run, pairs: [{target.md: alpha.md}]}
  beta:
    choice: {group: profile, states: Use beta.}
    subst: {scope: run, pairs: [{target.md: beta.md}]}
---
# Entry

Include [Child](child.md).
