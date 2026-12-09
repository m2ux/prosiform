---
prosiform:
  alpha:
    choice: {group: profile, states: Use alpha.}
    subst: {pairs: [{profile.md: alpha.md}]}
  beta:
    choice: {group: profile, states: Use beta.}
    subst: {pairs: [{profile.md: beta.md}]}
  small:
    choice: {group: scale, states: Use small.}
    subst: {pairs: [{profile.md: small.md}]}
  large:
    choice: {group: scale, states: Use large.}
    subst: {pairs: [{profile.md: large.md}]}
---
# Entry

Follow [¬ Profile](profile.md).
