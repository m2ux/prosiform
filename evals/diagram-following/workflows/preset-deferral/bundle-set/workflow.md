---
prosiform: {}
---
# Retrieval

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Solicit
    Solicit --> Mirror
    Mirror -->|live| Serve
    Mirror -->|stored| Restore
    Serve --> Exit((( )))
    Restore --> Exit

    click Solicit href "elements/solicit.md"
    click Mirror href "elements/mirror.md"
    click Serve href "elements/serve.md"
    click Restore href "elements/restore.md"
    click Entry href "elements/entry.md"
    click Exit href "elements/exit.md"
```
