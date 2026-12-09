# § Instructions

Run `pf` with no arguments, then follow the guidance it prints. Follow the Model section next.

# Model

```mermaid
classDiagram
    class Ticket
    class Review
    Ticket --> Review

    link Ticket "#ticket" "The ticket type" _blank
    link Review "#review"
```

# Ticket

# Review
