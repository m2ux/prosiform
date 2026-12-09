---
prosiform: {}
---
# Audit

The diagram is the workflow. Each state's section says what to do in that state and, by its marks, what it hands on.

```mermaid
flowchart TD
    Entry(( )) --> Survey
    Survey --> Fork@{ shape: fork }
    Fork --> Source["⇉ source"]
    Fork --> Tests["⇉ tests"]
    Source -->|reviewed| Join@{ shape: join }
    Tests -->|tested| Join
    Join --> Report
    Report --> Exit((( )))

    click Entry href "states/entry.md"
    click Survey href "states/survey.md"
    click Fork href "parallel.md#fork"
    click Source href "review.md#source"
    click Tests href "review.md#tests"
    click Join href "parallel.md#join"
    click Report href "states/report.md"
    click Exit href "states/exit.md"
```
