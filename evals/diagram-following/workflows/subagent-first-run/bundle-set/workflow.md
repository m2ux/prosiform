---
prosiform: {}
---
# Delegation

The diagram is the workflow. Each element's section says what to do in that element, by its marks what it hands on, and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Allot
    Allot -->|entrusted| Entrust
    Allot -->|cascaded| Cascade
    Entrust --> Tidy
    Cascade --> Tidy
    Tidy --> Exit((( )))

    click Allot href "elements/allot.md"
    click Entrust href "elements/entrust.md"
    click Cascade href "elements/cascade.md"
    click Tidy href "elements/tidy.md"
    click Entry href "elements/entry.md"
    click Exit href "elements/exit.md"
```
