---
prosiform: {}
---
# Change

The diagram is the workflow. Each element's section says what to do in that element and, by its marks, what it hands on.

```mermaid
flowchart TD
    Entry(( )) --> Prepare
    Prepare --> Deliver
    Deliver --> Exit((( )))

    click Entry href "elements/entry.md"
    click Prepare href "elements/prepare.md"
    click Deliver href "elements/deliver.md"
    click Exit href "elements/exit.md"
```
