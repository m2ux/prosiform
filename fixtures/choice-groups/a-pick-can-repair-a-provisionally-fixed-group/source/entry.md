---
prosiform:
  a:
    choice: {group: alpha, states: Activate alpha.}
    subst:
      scope: run
      pairs:
        - left.md: left-a.md
        - check-a.md: quiet.md
        - need-a.md: ready.md
  afixed:
    choice: {group: alpha, states: Follow the selected alpha route.}
  b:
    choice: {group: beta, states: Activate beta.}
    subst:
      scope: run
      pairs:
        - right.md: right-b.md
        - check-b.md: quiet.md
        - need-b.md: ready.md
  bfixed:
    choice: {group: beta, states: Follow the selected beta route.}
---
# Entry

## Start

Read [Left](left.md) and [Right](right.md).

Follow [¬ Alpha](need-a.md#part) and [¬ Beta](need-b.md#part).

## Selected

Route marker.
