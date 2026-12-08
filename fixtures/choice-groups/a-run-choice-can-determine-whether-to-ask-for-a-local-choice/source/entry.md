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
  plain:
    choice: {group: run, states: Select the local profile.}
    subst: {scope: run, pairs: []}
---
# Entry

Follow [¬ Profile](profile.md).
