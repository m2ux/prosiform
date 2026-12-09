---
prosiform: {}
---
# Release notes

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Compose
    Compose -->|review| Vet
    Compose -->|direct| Issue
    Vet --> Issue
    Issue --> Exit((( )))

    click Compose href "elements/compose.md"
    click Issue href "elements/issue.md"
    click Entry href "elements/entry.md"
    click Exit href "elements/exit.md"
```
