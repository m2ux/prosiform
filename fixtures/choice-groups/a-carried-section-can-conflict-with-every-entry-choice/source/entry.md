---
prosiform:
  fixed:
    subst: {pairs: [{profile.md: fixed.md}]}
  alpha:
    choice: {group: profile, states: Use alpha.}
    subst: {pairs: [{profile.md: alpha.md}]}
  beta:
    choice: {group: profile, states: Use beta.}
    subst: {pairs: [{profile.md: beta.md}]}
---
# Entry

Include [Details](entry.md#details "fixed").

Follow [¬ Profile](profile.md).

## Details

Follow the selected profile.
