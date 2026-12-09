# § Instructions

Run `pf` with no arguments, then follow the guidance it prints. Follow the Lifecycle section next.

# Lifecycle

```mermaid
stateDiagram-v2
    [*] --> link
    link --> done : retry @ ops.md
    link Ops "ops.md"
```
