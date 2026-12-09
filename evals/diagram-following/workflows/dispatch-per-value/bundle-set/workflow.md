---
prosiform: {}
---
# Triage

[Diagram](diagram.md)

```mermaid
flowchart TD
    Entry(( )) --> Sort
    Sort -->|row| Fork@{ shape: fork }
    Fork --> Finding["⇉ finding"]
    Finding -->|classified| Join@{ shape: join }
    Join --> Report
    Report --> Exit((( )))

    click Entry href "elements/entry.md"
    click Sort href "elements/sort.md"
    click Fork href "parallel.md#fork"
    click Finding href "classify.md#finding"
    click Join href "parallel.md#join"
    click Report href "elements/report.md"
    click Exit href "elements/exit.md"
```
