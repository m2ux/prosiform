# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Triage](#triage) next.

# Triage

```mermaid
flowchart LR
    Roster[roster.csv] -- finding row --> Classify@{ shape: fork, label: "⇉ Classify the finding" }
    click Classify href "classify.bundle.md"
    Classify -- severity --> Gathered@{ shape: join }
    Gathered --> Report[Report one line per finding]
```
