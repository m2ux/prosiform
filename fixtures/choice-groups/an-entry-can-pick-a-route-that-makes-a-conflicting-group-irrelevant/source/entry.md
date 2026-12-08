---
prosiform:
  fixed:
    subst: {pairs: [{profile.md: fixed.md}]}
  alpha:
    choice: {group: local, states: Use alpha.}
    subst: {pairs: [{profile.md: alpha.md}]}
  beta:
    choice: {group: local, states: Use beta.}
    subst: {pairs: [{profile.md: beta.md}]}
  small:
    choice: {group: profile, states: Use small.}
    subst: {scope: run, pairs: [{profile.md: small.md}]}
  large:
    choice: {group: profile, states: Use large.}
    subst: {scope: run, pairs: [{profile.md: large.md}]}
---
# Entry

Follow [¬ Profile](profile.md).
