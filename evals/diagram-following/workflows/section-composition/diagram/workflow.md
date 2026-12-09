---
prosiform: {}
---
# Change

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Lodge
    Lodge -->|config| Configure
    Lodge -->|code| Assess
    Assess -->|large| Migrate
    Assess -->|small| Amend
    Configure --> Close
    Migrate --> Close
    Amend --> Close
    Close --> Exit((( )))

    click Entry href "elements/entry.md"
    click Lodge href "elements/lodge.md"
    click Configure href "elements/configure.md"
    click Assess href "elements/assess.md"
    click Migrate href "elements/migrate.md"
    click Amend href "elements/amend.md"
    click Close href "elements/close.md"
    click Exit href "elements/exit.md"
```
