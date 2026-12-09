---
prosiform: {}
---
# Prepare

Write `actions/prepare.txt` containing `prepared`.

1. [⇉ plan](../plan.md#work).

```mermaid
flowchart LR
    Fan@{ shape: fork } --> Source["⇉ source"]
    Fan --> Tests["⇉ tests"]
    Source -->|reviewed| Gathered@{ shape: join }
    Tests -->|tested| Gathered
    click Fan href "../parallel.md#fork"
    click Source href "../review.md#source"
    click Tests href "../review.md#tests"
    click Gathered href "../parallel.md#join"
```
