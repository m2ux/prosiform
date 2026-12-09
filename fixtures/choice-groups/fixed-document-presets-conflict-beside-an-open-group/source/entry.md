---
prosiform:
  alpha:
    choice: {group: harness, states: Use alpha.}
    subst: {pairs: [{target.md: alpha.md}]}
  beta:
    choice: {group: profile, states: Use beta.}
    subst: {pairs: [{target.md: beta.md}]}
  extra:
    choice: {group: mode, states: Use extra.}
    subst: {scope: run, pairs: []}
  another:
    choice: {group: mode, states: Use another.}
    subst: {scope: run, pairs: []}
---
# Entry

Follow [Target](target.md).
