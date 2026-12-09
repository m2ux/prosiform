# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Triage](#triage) next.

# Triage

```mermaid
flowchart LR
    Roster[roster.csv] -- finding row --> Fan@{ shape: fork }
    Fan --> Classify["⇉ Classify the finding"]
    click Classify href "classify.bundle.md"
    Classify -- severity --> Gathered@{ shape: join }
    Gathered --> Report[Report one line per finding]
```
