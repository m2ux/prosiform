# Named Pick Selectors

Status: E01 W00 admits the local-group contract after public source/result scrutiny. E01 implementation remains planned. Expected-result files are hand-written future outcomes, not compiler output or native acceptance. E00's completed scrutiny and the frozen 0.36.0 controls retain their delivered evidence.

## Goal

An author can request one choice in each independent local group without declaring combined presets. The motivating link is:

```markdown
[¬ workflow](workflow.md "?harness, ?profile")
```

The harness group offers codex and claude; the profile group offers fixture and production. These names are public synthetic example identifiers, not built-in providers or runtime configuration. Every declared group uses the same mechanism.

## Planned Behavior

- ?group requests a choice for the named local group; its suffix is a complete group identifier under the group's normalization rules, not a preset prefix or file path
- A fixed alternative and a different open group compose, as in codex, ?profile
- Bare ? retains the planned meaning of all otherwise unresolved relevant groups; the unnamed single-group source remains in the same model
- Every relevant required group has one selected alternative; a named token does not supply that selection or choose a default
- Unknown groups, missing choices, conflicting selections, reserved selector spellings and requests that contradict fixed groups receive explicit refusals
- Repeatable --pick names one alternative per requested open group; group membership identifies which request it answers
- Entry and deferred references may leave several groups open; dispatch leaves at most one open group and reports every unresolved group otherwise
- Deferred titles and published dispatches preserve fixed, requested and chosen group identities; brief independence and optional stubs retain their existing rules
- Existing invocation/link fields retain requested selector text, while existing planned group/selection fields identify the result; no new ledger schema or configuration inheritance is introduced
- Profile alternatives explicitly route a reference to their source file. A selector does not discover a path, read SKILL.md or carry application values by itself

## Task Ownership

| Task | Named-selector responsibility | Criterion |
| --- | --- | --- |
| E01 W00 | Scrutinise candidate source/result files before stating the token grammar, normalization, invalid-request remedies and group contract | AC1 |
| E01 W01 | Resolve requested groups and cardinality without changing ordinary or stub scope | AC2, AC3 |
| E01 W02 | Wire named tokens, repeatable picks, preserved titles, dispatch limits, briefs and selection facts | AC4, AC5, AC6 |
| E01 W03 | Publish named and mixed fixed/open examples and guide sections | AC7 |
| E01 W04 | List the group identities that named selectors address | AC8 |
| E01 W05 | Observe one representative changed named-pick path within the existing four-context bound | AC9 |

## Scrutinized Files

[Source entry](specimens/named-selectors/proposed/entry.md), [workflow](specimens/named-selectors/proposed/workflow.md), [expected binding matrix](specimens/named-selectors/expected/bindings.json) and [invocations/refusals](specimens/named-selectors/expected/picks.txt) are retained with the completed W00 scrutiny ruling. [The specimen README](specimens/named-selectors/README.md) identifies their provenance and support boundary. The [group contract](choice-groups-contract.md) owns the rules and the [group matrix](choice-groups-matrix.md) maps the cases. No proposed result is labelled actual bundler output.

## Scope Of This Plan Change

The request is folded into existing rows and criteria. Task numbers, lanes and the bounded observation allowance retain their recorded values. Prerequisites and priority labels implement the user's E01-first order: E01=3, E02=2, E03=1. E01 ships first without ledger/import implementation. E02 W01 projects E01 selection facts and W02 aligns the accepted ledger clauses at admission; E03 W02 integrates pure imports with groups, the ledger and the existing listing. Imports carry no choice roles. F44 is a separate declaration-rule issue. This record admits group clauses only. Product implementation, release evidence and the bounded native observation belong to their declared later rows.
