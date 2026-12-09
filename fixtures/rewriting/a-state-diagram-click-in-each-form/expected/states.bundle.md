# § Instructions

Run `pf` with no arguments, then follow the guidance it prints. Follow the States section next.

# States

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Done

    click Pending href "#pending"
    click Done "#done" "The finished state"
```

# Pending

# Done
