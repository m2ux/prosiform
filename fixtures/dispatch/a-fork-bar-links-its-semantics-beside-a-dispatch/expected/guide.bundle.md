# § Instructions

Run `pf` with no arguments, then follow the guidance it prints. Follow the Triage section next.

# Triage

```mermaid
flowchart LR
    Roster[Roster] -- finding row --> Fan@{ shape: fork }
    click Roster href "#roster"
    click Fan href "#fork"
    Fan --> Classify["⇉ Classify"]
    click Classify href "classify.bundle.md"
    Classify -- severity --> Gathered@{ shape: join }
    click Gathered href "#join"
    Gathered --> Report[Report]
    click Report href "#report"
```

## Roster

Read the findings in `roster.csv`, one per row.

## Report

Write one line per finding, naming its severity.

# Parallel

### Fork

Start every branch leaving the fork at once, one per value its incoming edge carries. A failure cancels nothing.

### Join

Go on once every branch reaching the join has answered.
