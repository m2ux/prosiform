# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Triage](#triage) next.

# Triage

```mermaid
flowchart LR
    Roster[roster.csv] -- finding row --> Fan@{ shape: fork }
    click Fan href "#parallel"
    Fan --> Classify["⇉ Classify the finding"]
    click Classify href "classify.bundle.md"
    Classify -- severity --> Gathered@{ shape: join }
    Gathered --> Report[Report one line per finding]
```

# Parallel

Start every branch leaving the fork at once, one per value its incoming edge carries. A failure cancels nothing. Go on from the join once every branch has answered.
