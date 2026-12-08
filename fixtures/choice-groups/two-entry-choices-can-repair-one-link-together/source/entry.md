---
prosiform:
  body:
    choice: {group: location, states: Use body only.}
    subst: {pairs: [{child.md: 'child.md#body'}]}
  full:
    choice: {group: location, states: Use the whole document.}
  alpha:
    choice: {group: profile, states: Use alpha.}
    subst: {scope: run, pairs: [{target.md: alpha.md}]}
  beta:
    choice: {group: profile, states: Use beta.}
    subst: {scope: run, pairs: [{target.md: beta.md}]}
---
# Entry

Include [Child](child.md).
