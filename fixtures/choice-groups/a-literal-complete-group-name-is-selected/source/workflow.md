---
prosiform:
  " Codex ":
    choice: {group: " harness/profile ", states: Use binding 1.}
    subst: {pairs: [{route1.md: selected1.md}]}
  "Hash":
    choice: {group: "harness#profile", states: Use binding 2.}
    subst: {pairs: [{route2.md: selected2.md}]}
  "Colon":
    choice: {group: "harness:profile", states: Use binding 3.}
    subst: {pairs: [{route3.md: selected3.md}]}
  "Backslash":
    choice: {group: "harness\\profile", states: Use binding 4.}
    subst: {pairs: [{route4.md: selected4.md}]}
  "Spaced":
    choice: {group: "test profile", states: Use binding 5.}
    subst: {pairs: [{route5.md: selected5.md}]}
  "Hyphen":
    choice: {group: "test-profile", states: Use binding 6.}
    subst: {pairs: [{route6.md: selected6.md}]}
---
# Workflow

Use [binding 1](route1.md).

Use [binding 2](route2.md).

Use [binding 3](route3.md).

Use [binding 4](route4.md).

Use [binding 5](route5.md).

Use [binding 6](route6.md).
