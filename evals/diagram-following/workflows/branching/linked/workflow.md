---
prosiform: {}
---
# Incident

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it, and a decision names the document stating which of its edges applies.

```mermaid
flowchart TD
    Entry(( )) --> Intake
    Intake --> Triage
    Triage --> Escalate
    Triage --> Queue
    Escalate --> Notify
    Notify --> Resolve
    Queue --> Resolve
    Resolve --> Exit((( )))

    click Entry href "elements/entry.md"
    click Intake href "elements/intake.md"
    click Triage href "elements/triage.md"
    click Escalate href "elements/escalate.md"
    click Notify href "elements/notify.md"
    click Queue href "elements/queue.md"
    click Resolve href "elements/resolve.md"
    click Exit href "elements/exit.md"
```
