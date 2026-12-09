---
prosiform: {}
---
# Triage

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Classify
    Classify -->|charter| Charter
    Classify -->|breakdown| Breakdown
    Classify -->|change| Change
    Classify -->|hold| Hold
    Charter --> Exit((( )))
    Breakdown --> Exit
    Change --> Exit
    Hold --> Exit

    click Classify href "elements/classify.md"
    click Charter href "elements/charter.md"
    click Breakdown href "elements/breakdown.md"
    click Change href "elements/change.md"
    click Hold href "elements/hold.md"
    click Entry href "elements/entry.md"
    click Exit href "elements/exit.md"
```
