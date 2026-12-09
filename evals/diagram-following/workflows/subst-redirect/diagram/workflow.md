---
prosiform:
  default:
    subst:
      pairs:
        - {elements/approve.md: ../alternates/approve.md}
---
# Release

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

The release uses the [Stage](elements/stage.md "release") preset selection.

```mermaid
flowchart TD
    Entry(( )) --> Outline
    Outline -->|minor| Approve
    Outline -->|major| Amend
    Amend --> Inspect
    Inspect -->|ship| Stage
    Inspect -->|hold| Approve
    Stage --> Gate
    Gate --> Approve
    Approve --> Exit((( )))

    click Entry href "elements/entry.md"
    click Outline href "elements/outline.md"
    click Approve href "elements/approve.md"
    click Amend href "elements/amend.md"
    click Stage href "elements/stage.md"
    click Exit href "elements/exit.md"
```
