---
prosiform: {}
---
# Triage

The diagram is the workflow. Each state's section says what to do in that state and, by its marks, what it hands on.

```mermaid
flowchart TD
    Entry(( )) --> Sort
    Sort --> Report
    Report --> Exit((( )))

    click Entry href "states/entry.md"
    click Sort href "states/sort.md"
    click Report href "states/report.md"
    click Exit href "states/exit.md"
```
