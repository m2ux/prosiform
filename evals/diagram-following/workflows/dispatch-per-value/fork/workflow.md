---
prosiform: {}
---
# Triage

The diagram is the workflow. Each state's section says what to do in that state and, by its marks, what it hands on.

```mermaid
flowchart TD
    Entry(( )) --> Sort
    Sort -->|row| Fork@{ shape: fork }
    Fork --> Finding["⇉ finding"]
    Finding -->|classified| Join@{ shape: join }
    Join --> Report
    Report --> Exit((( )))

    click Entry href "states/entry.md"
    click Sort href "states/sort.md"
    click Fork href "parallel.md#fork"
    click Finding href "classify.md#finding"
    click Join href "parallel.md#join"
    click Report href "states/report.md"
    click Exit href "states/exit.md"
```
