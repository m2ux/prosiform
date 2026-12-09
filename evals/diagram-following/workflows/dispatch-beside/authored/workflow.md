---
prosiform: {}
---
# Change

The diagram is the workflow. Each element's section says what to do in that element and what it hands to a sub-agent.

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
