---
prosiform:
  initiative:
    choice: States a goal and lists its epics.
    subst: {pairs: [{body.md: initiative-body.md}]}
  epic:
    choice: Lists its tasks in a Work Breakdown table.
    subst: {pairs: [{body.md: epic-body.md}]}
  task:
    choice: One pull request's worth of work.
    subst: {pairs: [{body.md: task-body.md}]}
  checks:
    group: {reviews: 1}
---
# Work Kind

Populate [the body](body.md).
