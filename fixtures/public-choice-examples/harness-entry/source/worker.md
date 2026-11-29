---
prosiform:
  default:
    brief: "#contract"
  alpha:
    choice: {group: component, states: The requested component is alpha.}
    subst: {pairs: [{component.md: component-alpha.md}]}
  beta:
    choice: {group: component, states: The requested component is beta.}
    subst: {pairs: [{component.md: component-beta.md}]}
  small:
    choice: {group: test, states: The requested test is small.}
    subst: {pairs: [{test.md: test-small.md}]}
  large:
    choice: {group: test, states: The requested test is large.}
    subst: {pairs: [{test.md: test-large.md}]}
  grouped:
    group: {checks: 1}
---
# Check Component

## Contract

### Given

- A requested check

### Leaves

- No files

### Answers

- Literal complete followed by the selected component and test names

## Procedure

Read the [component](component.md) and [test](test.md). Answer as the contract defines.
