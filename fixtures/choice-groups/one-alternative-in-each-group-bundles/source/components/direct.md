---
prosiform:
  alpha:
    choice:
      group: component
      states: The requested component is alpha.
    subst:
      pairs:
        - component.md: alpha.md
  beta:
    choice:
      group: component
      states: The requested component is beta.
    subst:
      pairs:
        - component.md: beta.md
  small:
    choice:
      group: test
      states: The test is small.
    subst:
      pairs:
        - test.md: small.md
  large:
    choice:
      group: test
      states: The test is large.
    subst:
      pairs:
        - test.md: large.md
---
# Check Component

Read the [component](component.md) and apply the [test](test.md), then answer with their names.
