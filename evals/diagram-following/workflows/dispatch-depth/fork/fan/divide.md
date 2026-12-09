---
prosiform: {}
---
# Divide

## Portion

```mermaid
flowchart LR
    Fan@{ shape: fork } --> East["⇉ east"]
    Fan --> West["⇉ west"]
    East -->|eastern map| Gathered@{ shape: join }
    West -->|western map| Gathered
    click Fan href "../parallel.md#fork"
    click East href "east.md#east"
    click West href "west.md#west"
    click Gathered href "../parallel.md#join"
```

1. [⇉ join](join.md#join).
