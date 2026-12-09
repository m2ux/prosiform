---
prosiform:
  alpha:
    choice: {group: profile, states: Use alpha.}
    subst: {pairs: [{child.md: alpha.md}]}
  beta:
    choice: {group: profile, states: Use beta.}
    subst: {pairs: [{child.md: beta.md}]}
---
# Entry

Include [Child](child.md).
