---
prosiform: {}
---
# Depth

[Diagram](diagram.md)

```mermaid
flowchart TD
    Entry(( )) --> Brief
    Brief -->|fanned| Fan
    Brief -->|lined| Route
    Route -->|asked| Query
    Route -->|relayed| Relay
    Query --> Resume
    Fan --> Wrap
    Relay --> Wrap
    Resume --> Wrap
    Wrap --> Exit((( )))

    click Brief href "elements/brief.md"
    click Fan href "elements/fan.md"
    click Route href "elements/route.md"
    click Query href "elements/query.md"
    click Relay href "elements/relay.md"
    click Resume href "elements/resume.md"
    click Wrap href "elements/wrap.md"
    click Entry href "elements/entry.md"
    click Exit href "elements/exit.md"
```
