---
prosiform: {}
---
# Triage

```mermaid
flowchart LR
    Roster[roster.csv] -- finding row --> Classify@{ shape: fork, label: "⇉ Classify the finding" }
    click Classify href "classify.md"
    Classify -- severity --> Gathered@{ shape: join }
    Gathered --> Report[Report one line per finding]
```
