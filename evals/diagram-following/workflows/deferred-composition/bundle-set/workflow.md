---
prosiform: {}
---
# Relocation

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Inventory
    Inventory --> Relocate
    Relocate --> Settle
    Settle --> Exit((( )))

    click Inventory href "elements/inventory.md"
    click Relocate href "elements/relocate.md"
    click Settle href "elements/settle.md"
    click Entry href "elements/entry.md"
    click Exit href "elements/exit.md"
```
