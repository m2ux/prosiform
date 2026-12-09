# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Triage](#triage) next.

# Triage

```mermaid
flowchart LR
    Roster[Roster] -- finding row --> Fan@{ shape: fork }
    click Roster href "#roster"
    click Fan href "#parallel"
    Fan --> Classify["⇉ Classify"]
    click Classify href "classify.bundle.md"
    Classify -- severity --> Gathered@{ shape: join }
    Gathered --> Report[Report]
    click Report href "#report"
```

## Roster

Read the findings in `roster.csv`, one per row.

## Report

Write one line per finding, naming its severity.

# Parallel

Start every branch leaving the fork at once, one per value its incoming edge carries. A failure cancels nothing. Go on from the join once every branch has answered.
