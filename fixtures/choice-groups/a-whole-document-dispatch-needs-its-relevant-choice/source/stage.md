---
prosiform:
  default:
    brief: "#given"
  Task:
    choice: One task.
    subst: {pairs: [{body.md: task-body.md}]}
  Epic:
    choice: Many tasks.
    subst: {pairs: [{body.md: epic-body.md}]}
---
# Stage

## Given

Read [the body](body.md#body).

## Steps

1. Do the work.

## Notes

See [the body](body.md#body).
