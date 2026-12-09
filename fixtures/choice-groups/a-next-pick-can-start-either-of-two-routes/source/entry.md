---
prosiform:
  a:
    choice: {group: alpha, states: Use the alpha entry.}
    subst: {scope: run, pairs: [{choice.md: alpha.md}]}
  afixed:
    choice: {group: alpha, states: Use the alpha choice supplied by the route.}
  b:
    choice: {group: beta, states: Use the beta entry.}
    subst: {scope: run, pairs: [{choice.md: beta.md}]}
  bfixed:
    choice: {group: beta, states: Use the beta choice supplied by the route.}
---
# Entry

Read [Choice](choice.md). Follow [¬ Body](choice.md#body).

## Part

Selected part.
