---
prosiform:
  default:
    brief: "#contract"
  alpha:
    subst: [{component.md: component-alpha.md}]
  small:
    choice: The requested test is small.
    subst: [{test.md: test-small.md}]
  large:
    choice: The requested test is large.
    subst: [{test.md: test-large.md}]
---
# Check Component

## Contract

### Given

- A requested check

### Leaves

- A binding receipt in actions/binding.txt

### Answers

- Literal complete followed by the selected component and test names

## Check

Read the [component](component.md) and [test](test.md). Write their names in actions/binding.txt as component followed by test, separated by one space. Answer as the [contract](#contract) defines.
