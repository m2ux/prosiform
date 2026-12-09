---
prosiform: {}
---
# Triage

```mermaid
flowchart LR
    Roster[roster.csv] -- finding row --> Fan@{ shape: fork }
    click Fan href "parallel.md"
    Fan --> Classify["⇉ Classify the finding"]
    click Classify href "classify.md"
    Classify -- severity --> Gathered@{ shape: join }
    Gathered --> Report[Report one line per finding]
```
