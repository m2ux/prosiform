---
prosiform: {}
---
# Dispatch Floor

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it.

```mermaid
flowchart TD
    Entry(( )) --> Pick
    Pick --> Pack
    Pack --> Post
    Post --> Exit((( )))

    click Pick href "elements/pick.md"
    click Pack href "elements/pack.md"
    click Post href "elements/post.md"
    click Entry href "elements/entry.md"
    click Exit href "elements/exit.md"
```
