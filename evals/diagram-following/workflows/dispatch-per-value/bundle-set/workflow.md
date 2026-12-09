---
prosiform: {}
---
# Triage

The diagram is the workflow. Each element's section says what to do in that element and, by its marks, what it hands on.

```mermaid
flowchart TD
    Entry(( )) --> Sort
    Sort --> Report
    Report --> Exit((( )))

    click Entry href "elements/entry.md"
    click Sort href "elements/sort.md"
    click Report href "elements/report.md"
    click Exit href "elements/exit.md"
```
