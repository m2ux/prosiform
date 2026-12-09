---
prosiform: {}
---
# Choice

The diagram is the workflow. Each element's section says what to do in that element and, by its marks, what it hands on.

```mermaid
flowchart TD
    Entry(( )) --> Enquire
    Enquire --> Confirm
    Confirm --> Exit((( )))

    click Entry href "elements/entry.md"
    click Enquire href "elements/enquire.md"
    click Confirm href "elements/confirm.md"
    click Exit href "elements/exit.md"
```
