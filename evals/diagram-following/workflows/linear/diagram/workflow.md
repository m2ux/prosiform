---
prosiform: {}
---
# Release

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Plan
    Plan --> Build
    Build --> Test
    Test --> Ship
    Ship --> Exit((( )))

    click Entry href "elements/entry.md"
    click Plan href "elements/plan.md"
    click Build href "elements/build.md"
    click Test href "elements/test.md"
    click Ship href "elements/ship.md"
    click Exit href "elements/exit.md"
```
