---
prosiform: {}
---
# Change

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Receive
    Receive -->|docs| Edit
    Receive -->|code| Assess
    Assess -->|low| Patch
    Assess -->|high| Harden
    Edit --> Proof
    Patch --> Verify
    Harden --> Audit
    Proof --> Merge
    Verify --> Merge
    Audit --> Merge
    Merge --> Exit((( )))

    click Entry href "elements/entry.md"
    click Receive href "elements/receive.md"
    click Assess href "elements/assess.md"
    click Edit href "elements/edit.md"
    click Patch href "elements/patch.md"
    click Harden href "elements/harden.md"
    click Merge href "elements/merge.md"
    click Exit href "elements/exit.md"
```
