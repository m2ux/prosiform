---
prosiform: {}
---
# Article

The diagram is the workflow. Each element's section says what to do in that element and which transition to take out of it, and a decision names the document stating which of its edges applies.

```mermaid
flowchart TD
    Entry(( )) --> Draft
    Draft --> Review
    Review --> Revise
    Review --> Publish
    Revise --> Check
    Check --> Review
    Publish --> Exit((( )))

    click Entry href "elements/entry.md"
    click Draft href "elements/draft.md"
    click Review href "elements/review.md"
    click Revise href "elements/revise.md"
    click Publish href "elements/publish.md"
    click Exit href "elements/exit.md"
```
