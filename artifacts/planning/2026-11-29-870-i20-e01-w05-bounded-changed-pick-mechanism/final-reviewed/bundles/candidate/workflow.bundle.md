# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Component Check](#component-check) next.

# Component Check

The diagram is the workflow.

```mermaid
flowchart TD
    Entry(( )) --> Choose
    Choose --> Exit((( )))
    click Entry href "#entry"
    click Choose href "#choose"
    click Exit href "#exit"
```

# Entry

Begin.

# Choose

1. Apply [Check Component](#check-component "alpha, ?test") for the test named in inputs/test.txt.
2. Retain the child's literal reply in actions/result.txt.

## Check Component

[⇉ Check Component](worker__check-alpha%2Bsmall.bundle.md) — The requested test is small.
[⇉ Check Component](worker__check-alpha%2Blarge.bundle.md) — The requested test is large.

### Given

- A requested check

### Leaves

- A binding receipt in actions/binding.txt

### Answers

- Literal complete followed by the selected component and test names

# Exit

The workflow is complete.
