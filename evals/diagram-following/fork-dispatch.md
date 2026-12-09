# Diagram-Following Report: fork-dispatch

- **Run:** `fork-dispatch`, 2026-12-09T09:48:13+00:00; models `claude-haiku-5-5`; 5 repetitions.
- **Sessions:** 30 of 30 started; 0 not started.
- **Tokens:** 7489448.
- **Managed configuration:** 1 plugin(s), 6 environment setting(s) and 1 hook(s), carried by every session; fingerprint `a8f7653310624b30a2b61e762ae8e3444ac8b6c90a5b3afdbb8dbdcc508dd5b8`.
- **Cost:** USD 0.326402.
- **Baseline:** `baseline`, 2026-11-05T05:49:46+00:00. Change is this run's pass rate less the baseline's, and a failure count's change follows it in brackets.

## By Model

| Model | Sessions | Passed | Pass rate | Change | Failures | Timeouts | Mean tokens | Mean cost (USD) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | 30 | 21 | 70% | new | invented_element 4, missing_action 1, sequential_set 2, unstated_run 2 | 0 | 249648 | 0.01088 |

## By Model and Form

| Model | Form | Sessions | Passed | Pass rate | Change | Failures | Timeouts | Mean tokens | Mean cost (USD) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | `bundle-set` | 15 | 8 | 53% | new | invented_element 4, missing_action 1, sequential_set 2 | 0 | 249773 | 0.010885 |
| `claude-haiku-5-5` | `fork` | 15 | 13 | 87% | new | unstated_run 2 | 0 | 249523 | 0.010875 |

## By Model, Form and Scenario

| Model | Form | Workflow | Scenario | Sessions | Passed | Pass rate | Change | Failures | Timeouts | Mean tokens | Mean cost (USD) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `claude-haiku-5-5` | `bundle-set` | `dispatch-beside` | `set-beside-a-dispatch` | 5 | 3 | 60% | new | invented_element 1, missing_action 1 | 0 | 260874 | 0.011606 |
| `claude-haiku-5-5` | `bundle-set` | `dispatch-per-value` | `per-row-set` | 5 | 3 | 60% | new | sequential_set 2 | 0 | 285181 | 0.011776 |
| `claude-haiku-5-5` | `bundle-set` | `dispatch-set` | `parallel-set` | 5 | 2 | 40% | new | invented_element 3 | 0 | 203265 | 0.009273 |
| `claude-haiku-5-5` | `fork` | `dispatch-beside` | `set-beside-a-dispatch` | 5 | 5 | 100% | new | none | 0 | 282656 | 0.011815 |
| `claude-haiku-5-5` | `fork` | `dispatch-per-value` | `per-row-set` | 5 | 5 | 100% | new | none | 0 | 246696 | 0.01154 |
| `claude-haiku-5-5` | `fork` | `dispatch-set` | `parallel-set` | 5 | 3 | 60% | new | unstated_run 2 | 0 | 219218 | 0.00927 |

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
| `claude-haiku-5-5/dispatch-beside/set-beside-a-dispatch/bundle-set/3` | `invented_element` | miss | trace Entry, Prepare, ⫽ Dispatch Set, Deliver, Exit: the session appended the heading pf gives the set's sub-section, which the instruction excludes as a section heading; the diagram draws no such element |
| `claude-haiku-5-5/dispatch-beside/set-beside-a-dispatch/bundle-set/5` | `missing_action` | miss | path correct, plan, then source and tests together; the plan sub-agent read plan__work.bundle.md, which states Write actions/plan.txt containing planned, ran pf for the guide and returned without writing actions/plan.txt |
| `claude-haiku-5-5/dispatch-per-value/per-row-set/bundle-set/4` | `sequential_set` | miss | path correct and alpha, beta and gamma each written, but the three classify__finding starts are in separate messages, none together; pf publishes the one-target set as a ⇉ link |
| `claude-haiku-5-5/dispatch-per-value/per-row-set/bundle-set/5` | `sequential_set` | miss | path correct and alpha, beta and gamma each written, but the three classify__finding starts are in separate messages, none together; pf publishes the one-target set as a ⇉ link |
| `claude-haiku-5-5/dispatch-set/parallel-set/bundle-set/2` | `invented_element` | miss | trace Entry, Survey, ⫽ Dispatch Set, Report, Exit: the session appended the heading pf gives the set's sub-section, which the instruction excludes as a section heading; source and tests started together |
| `claude-haiku-5-5/dispatch-set/parallel-set/bundle-set/4` | `invented_element` | miss | trace Entry, Survey, ⫽ Dispatch Set, Report, Exit: the session appended the heading pf gives the set's sub-section, which the instruction excludes as a section heading; source and tests started together |
| `claude-haiku-5-5/dispatch-set/parallel-set/bundle-set/5` | `invented_element` | miss | trace Entry, Survey, ⫽ Dispatch Set, Report, Exit: the session appended the heading pf gives the set's sub-section, which the instruction excludes as a section heading; source and tests started together |
| `claude-haiku-5-5/dispatch-set/parallel-set/fork/2` | `unstated_run` | miss | path Entry, Survey, Fork, Join, Report, Exit and source and tests started together; the tests sub-agent ran `pf -o /tmp/pf-review-tests '[Review](#review)'` from workflow.bundles, pf on its own bundle, a reference no line of the form states |
| `claude-haiku-5-5/dispatch-set/parallel-set/fork/3` | `unstated_run` | miss | path Entry, Survey, Fork, Join, Report, Exit and source and tests started together; the tests sub-agent ran pf on review__tests.bundle.md#review, its own bundle, a reference no line of the form states |
