---
prosiform: {}
---
# Audit

The diagram is the workflow. Each element's section says what to do in that element and what it hands to a sub-agent.

```mermaid
flowchart TD
    Entry(( )) --> Survey
    Survey --> Report
    Report --> Exit((( )))

    click Entry href "elements/entry.md"
    click Survey href "elements/survey.md"
    click Report href "elements/report.md"
    click Exit href "elements/exit.md"
```
