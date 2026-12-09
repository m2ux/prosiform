# § Instructions

Run `pf` with no arguments, then follow the guidance it prints. Follow the Guide section next.

# Guide

```mermaid
flowchart LR
  G["⇉ Gather"] --> D["⇉ Decide"] --> P["⇉ Plain"]
  click G "stages/gather.bundle.md"
  %% G on haiku
  click D "stages/decide-deep.bundle.md" "deep"
  %% D on opus
  click P "stages/plain.bundle.md"
```

- Nested:

  ```mermaid
  flowchart LR
    X["⇉ Gather"]
    click X "stages/gather.bundle.md"
    %% X on haiku
  ```
