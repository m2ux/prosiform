---
prosiform: {}
---
# Batch

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Load
    Load --> Measure
    Measure -->|rework| Rework
    Measure -->|accept| Accept
    Rework --> Retest
    Retest --> Measure
    Accept --> Exit((( )))

    click Entry href "elements/entry.md"
    click Load href "elements/load.md"
    click Measure href "elements/measure.md"
    click Rework href "elements/rework.md"
    click Accept href "elements/accept.md"
    click Exit href "elements/exit.md"
```
