---
prosiform: {}
---
# Chain

The diagram is the workflow. Each element's section says what to do in that element and, by its marks, what it hands on.

```mermaid
flowchart TD
    Entry(( )) --> Request
    Request --> Handover
    Handover --> Exit((( )))

    click Entry href "elements/entry.md"
    click Request href "elements/request.md"
    click Handover href "elements/handover.md"
    click Exit href "elements/exit.md"
```
