---
prosiform:
  fixed:
    choice: {group: harness, states: Use fixed.}
    subst: {scope: run, pairs: [{target.md: missing.md}]}
  alpha:
    choice: {group: profile, states: Use alpha.}
    group: {review: 1}
    subst: {pairs: [{target.md: alpha.md}]}
  beta:
    choice: {group: profile, states: Use beta.}
    group: {review: 1}
    subst: {pairs: [{target.md: beta.md}]}
---
# Entry

Follow [¬ target](target.md).
