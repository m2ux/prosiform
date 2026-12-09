---
prosiform: {}
---
# Delivery

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Scope
    Scope -->|test| Lint
    Scope -->|release| Stage
    Lint --> Unit
    Unit --> Release
    Stage -->|build| Bundle
    Stage -->|announce| Announce
    Bundle --> Package
    Package --> Sign
    Sign --> Release
    Announce --> Notify
    Notify --> Release
    Release --> Exit((( )))

    click Entry href "elements/entry.md"
    click Scope href "elements/scope.md"
    click Lint href "elements/lint.md"
    click Unit href "elements/unit.md"
    click Stage href "elements/stage.md"
    click Bundle href "elements/bundle.md"
    click Announce href "elements/announce.md"
    click Notify href "elements/notify.md"
    click Release href "elements/release.md"
    click Exit href "elements/exit.md"
```
