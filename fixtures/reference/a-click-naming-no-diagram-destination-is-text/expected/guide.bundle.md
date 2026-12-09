# § Instructions

Run `pf` with no arguments, then follow the guidance it prints. Follow the Lifecycle section next.

# Lifecycle

An example of the click syntax, written in a fence holding no diagram:

```text
click Open href "states/open.md"
click Closed "states/closed.md"
```

A diagram whose clicks call script rather than naming a destination:

```mermaid
flowchart LR
    Open --> Closed

    click Open opened "states/open.md"
    click Closed call closed("states/closed.md")
```
