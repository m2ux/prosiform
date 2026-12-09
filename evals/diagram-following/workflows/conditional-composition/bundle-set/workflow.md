---
prosiform: {}
---
# Upgrade

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Sample
    Sample --> Gauge
    Gauge -->|large| Convert
    Gauge -->|small| Finish
    Convert --> Finish
    Finish --> Exit((( )))

    click Sample href "elements/sample.md"
    click Gauge href "elements/gauge.md"
    click Finish href "elements/finish.md"
    click Entry href "elements/entry.md"
    click Exit href "elements/exit.md"
```
