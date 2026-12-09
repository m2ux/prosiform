---
prosiform: {}
---
# Change

The diagram is the workflow. Each element's section says what to do in that element and, by its marks, what it hands on.

```mermaid
flowchart TD
    Entry(( )) --> Prepare
    Prepare --> Fork@{ shape: fork }
    Fork --> Source["⇉ source"]
    Fork --> Tests["⇉ tests"]
    Source -->|reviewed| Join@{ shape: join }
    Tests -->|tested| Join
    Join --> Deliver
    Deliver --> Exit((( )))

    click Entry href "elements/entry.md"
    click Prepare href "elements/prepare.md"
    click Fork href "parallel.md#fork"
    click Source href "review.md#source"
    click Tests href "review.md#tests"
    click Join href "parallel.md#join"
    click Deliver href "elements/deliver.md"
    click Exit href "elements/exit.md"
```
