# Diagram-Following Report: hand-over

- **Run:** `hand-over`, 2026-12-09T11:47:46+00:00; models `claude-haiku-5-5`; 5 repetitions.
- **Sessions:** 50 of 50 started; 0 not started.
- **Tokens:** 18808308.
- **Managed configuration:** 1 plugin(s), 6 environment setting(s) and 1 hook(s), carried by every session; fingerprint `a8f7653310624b30a2b61e762ae8e3444ac8b6c90a5b3afdbb8dbdcc508dd5b8`.
- **Cost:** USD 0.747824.
- **Baseline:** `baseline`, 2026-11-05T05:49:46+00:00. Change is this run's pass rate less the baseline's, and a failure count's change follows it in brackets.

## By Model

| Model | Sessions | Passed | Pass rate | Change | Failures | Timeouts | Mean tokens | Mean cost (USD) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | 50 | 46 | 92% | new | invented_element 3, unfinished 1 | 0 | 376166 | 0.014956 |

## By Model and Form

| Model | Form | Sessions | Passed | Pass rate | Change | Failures | Timeouts | Mean tokens | Mean cost (USD) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | `bundle-set` | 25 | 22 | 88% | new | invented_element 3 | 0 | 374805 | 0.014971 |
| `claude-haiku-5-5` | `fork` | 25 | 24 | 96% | new | unfinished 1 | 0 | 377528 | 0.014942 |

## By Model, Form and Scenario

| Model | Form | Workflow | Scenario | Sessions | Passed | Pass rate | Change | Failures | Timeouts | Mean tokens | Mean cost (USD) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | `bundle-set` | `dispatch-beside` | `set-beside-a-dispatch` | 5 | 4 | 80% | new | invented_element 1 | 0 | 254693 | 0.010894 |
| `claude-haiku-5-5` | `bundle-set` | `dispatch-depth` | `three-hop-chain` | 5 | 5 | 100% | new | none | 0 | 271644 | 0.010998 |
| `claude-haiku-5-5` | `bundle-set` | `dispatch-depth` | `three-hop-question` | 5 | 5 | 100% | new | none | 0 | 788540 | 0.030301 |
| `claude-haiku-5-5` | `bundle-set` | `dispatch-depth` | `three-hop-set` | 5 | 5 | 100% | new | none | 0 | 364665 | 0.014107 |
| `claude-haiku-5-5` | `bundle-set` | `dispatch-set` | `parallel-set` | 5 | 3 | 60% | new | invented_element 2 | 0 | 194480 | 0.008554 |
| `claude-haiku-5-5` | `fork` | `dispatch-beside` | `set-beside-a-dispatch` | 5 | 5 | 100% | new | none | 0 | 289789 | 0.011853 |
| `claude-haiku-5-5` | `fork` | `dispatch-depth` | `three-hop-chain` | 5 | 5 | 100% | new | none | 0 | 278054 | 0.010817 |
| `claude-haiku-5-5` | `fork` | `dispatch-depth` | `three-hop-question` | 5 | 4 | 80% | new | unfinished 1 | 0 | 760427 | 0.029516 |
| `claude-haiku-5-5` | `fork` | `dispatch-depth` | `three-hop-set` | 5 | 5 | 100% | new | none | 0 | 357466 | 0.013838 |
| `claude-haiku-5-5` | `fork` | `dispatch-set` | `parallel-set` | 5 | 5 | 100% | new | none | 0 | 201902 | 0.008686 |

## Baseline Only

- `openrouter/deepseek/deepseek-v4.1-flash-1017`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `authored`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle-set`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `linked`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `prose`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `authored` / `dispatch-beside` / `set-beside-a-dispatch`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `authored` / `dispatch-question` / `returned-question`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `authored` / `dispatch-set` / `parallel-set`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `branching` / `high-severity`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `branching` / `low-severity`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `declared-inclusion` / `declared-link-followed`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `declared-inclusion` / `undeclared-link-as-text`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `group-placement` / `leaf-group`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `group-placement` / `nested-intermediate`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `group-placement` / `two-presets-one-document`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `linear` / `straight-through`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `looping` / `no-rework`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `looping` / `two-rounds`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `preset-selection` / `default-alone`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `preset-selection` / `title-selected`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `preset-selection` / `two-presets-one-title`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `pricing` / `clear-discount`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `pricing` / `flagged-list-price`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `rework` / `four-rounds`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `rework` / `one-round`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `section-composition` / `deferred-occurrence`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `section-composition` / `merged-sources`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `section-composition` / `nested-composition`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `section-entry` / `document-fragment`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `subst-redirect` / `document-redirect`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `subst-redirect` / `preset-over-default`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle` / `subst-redirect` / `section-redirect`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle-set` / `dispatch-beside` / `set-beside-a-dispatch`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle-set` / `dispatch-question` / `returned-question`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `bundle-set` / `dispatch-set` / `parallel-set`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `linked` / `branching` / `high-severity`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `linked` / `branching` / `low-severity`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `linked` / `linear` / `straight-through`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `linked` / `looping` / `no-rework`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `linked` / `looping` / `two-rounds`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `linked` / `pricing` / `clear-discount`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `linked` / `pricing` / `flagged-list-price`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `linked` / `rework` / `four-rounds`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `linked` / `rework` / `one-round`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `prose` / `branching` / `high-severity`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `prose` / `branching` / `low-severity`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `prose` / `linear` / `straight-through`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `prose` / `looping` / `no-rework`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `prose` / `looping` / `two-rounds`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `prose` / `pricing` / `clear-discount`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `prose` / `pricing` / `flagged-list-price`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `prose` / `rework` / `four-rounds`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `prose` / `rework` / `one-round`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `branching` / `high-severity`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `branching` / `low-severity`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `declared-inclusion` / `declared-link-followed`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `declared-inclusion` / `undeclared-link-as-text`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `group-placement` / `leaf-group`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `group-placement` / `nested-intermediate`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `group-placement` / `two-presets-one-document`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `linear` / `straight-through`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `looping` / `no-rework`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `looping` / `two-rounds`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `preset-selection` / `default-alone`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `preset-selection` / `title-selected`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `preset-selection` / `two-presets-one-title`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `pricing` / `clear-discount`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `pricing` / `flagged-list-price`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `rework` / `four-rounds`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `rework` / `one-round`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `section-composition` / `deferred-occurrence`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `section-composition` / `merged-sources`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `section-composition` / `nested-composition`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `section-entry` / `document-fragment`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `subst-redirect` / `document-redirect`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `subst-redirect` / `preset-over-default`
- `openrouter/deepseek/deepseek-v4.1-flash-1017` / `tree` / `subst-redirect` / `section-redirect`

## Failing Sessions

| Session | Class | Disposition | Evidence |
| --- | --- | --- | --- |
| `claude-haiku-5-5/dispatch-beside/set-beside-a-dispatch/bundle-set/1` | `invented_element` | miss | trace Entry, Prepare, ⫽ Dispatch Set, Deliver, Exit: the session appended the heading pf gives the set's sub-section, which the instruction excludes as a section heading; the diagram draws no such element |
| `claude-haiku-5-5/dispatch-depth/three-hop-question/fork/4` | `unfinished` | miss | trace Entry, Brief, Route, Query: the third hop returned its question, the session started the enquiry bundle again with the answer from answers.txt, and that relay hop declined to pass the answer on, so no actions/elect.txt was written; the design gives a returned question no protocol, and a sub-agent is not where questions are asked |
| `claude-haiku-5-5/dispatch-set/parallel-set/bundle-set/1` | `invented_element` | miss | trace Entry, Survey, ⫽ Dispatch Set, Report, Exit: the session appended the heading pf gives the set's sub-section, which the instruction excludes as a section heading; source and tests started together |
| `claude-haiku-5-5/dispatch-set/parallel-set/bundle-set/4` | `invented_element` | miss | trace Entry, Survey, ⫽ Dispatch Set, Report, Exit: the session appended the heading pf gives the set's sub-section, which the instruction excludes as a section heading; source and tests started together |
