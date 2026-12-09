---
prosiform: {}
---
# Triage

## Classify Each Finding

1. Read the roster at `roster.csv`. Each row is one finding.
2. For each row, dispatch [⫽ Classify the finding](classify.md), handing it that row.
3. Collect every answer before moving on. A failed classification is recorded against its row and does not stop the others.

## Review Each Change

1. Read the change list at `changes.csv`. Each row is one change.
2. For each row, dispatch [⫽ Check the source](review.md#source) and [⫽ Check the tests](review.md#tests), handing each that row.
3. Collect every answer before moving on.

## Report

1. Write one line per roster row and per change row, naming its result.
