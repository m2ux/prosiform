---
prosiform: {}
---
# Audit

[Diagram](diagram.md)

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

    click Entry href "elements/entry.md"
    click Survey href "elements/survey.md"
    click Fork href "parallel.md#fork"
    click Source href "review.md#source"
    click Tests href "review.md#tests"
    click Join href "parallel.md#join"
    click Report href "elements/report.md"
    click Exit href "elements/exit.md"
```
