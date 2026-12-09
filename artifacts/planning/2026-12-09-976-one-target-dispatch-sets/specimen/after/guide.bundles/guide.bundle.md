# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Triage](#triage) next.

# Triage

## Classify Each Finding

1. Read the roster at `roster.csv`. Each row is one finding.
2. For each row, dispatch [Classify the finding](#⫽-dispatch-set), handing it that row.
3. Collect every answer before moving on. A failed classification is recorded against its row and does not stop the others.

### ⫽ Dispatch Set

[⇉ Classify the finding](classify.bundle.md)

## Review Each Change

1. Read the change list at `changes.csv`. Each row is one change.
2. For each row, dispatch [Check the source](#⫽-dispatch-set-1) and [Check the tests](#⫽-dispatch-set-1), handing each that row.
3. Collect every answer before moving on.

### ⫽ Dispatch Set

[⇉ Check the source](review__source.bundle.md)
[⇉ Check the tests](review__tests.bundle.md)

## Report

1. Write one line per roster row and per change row, naming its result.
