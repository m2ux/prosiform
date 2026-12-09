---
prosiform: {}
---
# Sort

Write `actions/sort.txt` containing `sorted`.

```mermaid
flowchart LR
    Rows[Rows] -->|row| Fan@{ shape: fork }
    Fan --> Finding["⇉ finding"]
    Finding -->|classified| Gathered@{ shape: join }
    click Rows href "#rows"
    click Fan href "../parallel.md#fork"
    click Finding href "../classify.md#finding"
    click Gathered href "../parallel.md#join"
```

## Rows

Read the rows of `inputs/rows.txt`, one a line.
