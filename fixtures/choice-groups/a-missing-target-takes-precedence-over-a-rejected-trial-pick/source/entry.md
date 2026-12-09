---
prosiform:
  alpha:
    choice: {group: local, states: Use alpha.}
    subst: {pairs: [{profile.md: alpha.md}]}
  beta:
    choice: {group: local, states: Use beta.}
    subst: {pairs: [{profile.md: beta.md}]}
  shadow:
    choice: {group: run, states: Replace the profile globally.}
    subst: {scope: run, pairs: [{profile.md: shadow.md}]}
  other:
    choice: {group: run, states: Use the other global profile.}
    subst: {scope: run, pairs: [{profile.md: other.md}]}
---
# Entry

Follow [¬ Profile](profile.md).

Follow [¬ Required](required.md).
