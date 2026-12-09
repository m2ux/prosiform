---
prosiform: {}
---
# Casework

The diagram is the workflow. Each element's section says what to do in that element, by its marks what it hands on, and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Receive
    Receive -->|ledger| Trace
    Receive -->|payroll| Audit
    Trace --> Exit((( )))
    Audit --> Exit

    click Entry href "elements/entry.md"
    click Receive href "elements/receive.md"
    click Trace href "elements/trace.md"
    click Audit href "elements/audit.md"
    click Exit href "elements/exit.md"
```
