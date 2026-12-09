---
prosiform: {}
---
# Triage

```mermaid
flowchart LR
    Roster[Roster] -- finding row --> Fan@{ shape: fork }
    click Roster href "#roster"
    click Fan href "parallel.md"
    Fan --> Classify["⇉ Classify"]
    click Classify href "classify.md"
    Classify -- severity --> Gathered@{ shape: join }
    Gathered --> Report[Report]
    click Report href "#report"
```

## Roster

Read the findings in `roster.csv`, one per row.

## Report

Write one line per finding, naming its severity.
