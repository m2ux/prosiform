---
prosiform: {}
---
# Release

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Freeze
    Freeze -->|feature| Tag
    Freeze -->|fix| Backport
    Tag --> Broadcast
    Backport --> Broadcast
    Broadcast --> Exit((( )))

    click Freeze href "elements/freeze.md"
    click Tag href "elements/tag.md"
    click Backport href "elements/backport.md"
    click Broadcast href "elements/broadcast.md"
    click Entry href "elements/entry.md"
    click Exit href "elements/exit.md"
```
