# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Triage](#triage) next.

# Triage

```mermaid
flowchart LR
    Roster[roster.csv] -- finding row --> Classify@{ shape: fork, label: "Classify the finding" }
    click Classify href "#classify"
    Classify -- severity --> Gathered@{ shape: join }
    Gathered --> Report[Report one line per finding]
```

# Classify

1. Read the finding row you were handed.
2. Assign a severity: critical, high, medium or low.
3. Answer with the row's id and its severity.
