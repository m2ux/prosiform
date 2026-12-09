---
prosiform: {}
---
# Audit

The diagram is the workflow. Each element's section says what to do there, each decision's section says what it weighs, and each condition's section says when its escape applies.

```mermaid
flowchart TD
    Entry(( )) --> Scope
    Scope --> Gather
    Gather --> Fork@{ shape: fork }
    Fork --> Source["⇉ source"]
    Fork --> Tests["⇉ tests"]
    Source -->|reviewed| Join@{ shape: join }
    Tests -->|tested| Join
    Join --> halves{"which halves?"}
    halves --> two[two halves]
    halves --> one[one half]
    two --> Weigh
    one --> Weigh
    Weigh --> Record
    Record --> verdict{"is it blocking?"}
    verdict --> blocking[blocking]
    verdict --> clean[clean]
    blocking --> Fix
    clean --> Publish
    Fix --> Publish
    Publish --> Exit((( )))

    click Entry href "elements/entry.md"
    click Scope href "elements/scope.md"
    click Gather href "elements/gather.md"
    click Fork href "parallel.md#fork"
    click Source href "review.md#source"
    click Tests href "review.md#tests"
    click Join href "parallel.md#join"
    click halves href "decisions/halves.md"
    click two href "conditions/two-halves.md"
    click one href "conditions/one-half.md"
    click Weigh href "elements/weigh.md"
    click Record href "elements/record.md"
    click verdict href "decisions/verdict.md"
    click blocking href "conditions/blocking.md"
    click clean href "conditions/clean.md"
    click Fix href "elements/fix.md"
    click Publish href "elements/publish.md"
    click Exit href "elements/exit.md"
```
