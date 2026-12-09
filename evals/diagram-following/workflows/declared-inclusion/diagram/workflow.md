---
prosiform: {}
---
# Delivery

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Receive
    Receive -->|internal| Inspect
    Receive -->|vendor| Liaise
    Inspect --> Verify
    Verify --> Archive
    Liaise --> Archive
    Archive --> Exit((( )))

    click Entry href "elements/entry.md"
    click Receive href "elements/receive.md"
    click Inspect href "elements/inspect.md"
    click Liaise href "elements/liaise.md"
    click Archive href "elements/archive.md"
    click Exit href "elements/exit.md"
```
