---
prosiform:
  default:
    level: judgement
    brief: "#contract"
  alpha:
    choice: {group: Component, states: The requested component is alpha.}
    subst: [{component.md: alpha.md}]
  small:
    choice: {group: test, states: The test is small.}
    subst: [{test.md: small.md}]
  beta:
    choice: {group: component, states: The requested component is beta.}
    subst: [{component.md: beta.md}]
  large:
    choice: {group: test, states: The test is large.}
    subst: [{test.md: large.md}]
  grouped:
    group: {checks: 1}
  recorded:
    stub: Reads the recorded check.
    subst: [{check.md: recorded-check.md}]
---
# Check

<div>Body syntax is outside a declaration listing.</div>

[Missing target](missing.md)
