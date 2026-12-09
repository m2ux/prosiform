# Diagram-Following Runbook

How each live run of the [diagram-following eval](README.md) is carried out, and how its failing sessions are triaged. A run follows its runbook below to the letter: its arguments, budget, stop rules and committed files are settled here, so the run makes no design judgement of its own. Every argument is an option of the [runner](run.py), whose meanings and defaults the README's [Running](README.md#running) section states.

## Triage Rubric

Every failing session a run records takes one disposition from this rubric before anything is committed.

| Disposition | Meaning | Action |
| --- | --- | --- |
| `miss` | The session had what it needed and did otherwise: its form states the path's walk, its inputs hold the scenario's values, and its records are what its transcript did. | Recorded with its evidence; the run continues. |
| `defect` | Something other than the agent departs: the form, the scenario, the instruction, the harness's reading of the stream, the runner's plumbing or the login. | The run stops, commits nothing, and escalates. |
| `unclear` | The evidence supports neither reading. | The run stops, commits nothing, and escalates, naming what would decide it. |

A run never edits a scenario, a workflow form, the instruction, the harness, the runner or the scorer, never re-runs one session to replace its result, and never removes a session's records. An escalation is an issue naming the session, its class, the evidence and the disposition; the run is repeated from the start once the fix it asks for lands.

### Evidence

A session's records sit at `results/<run-id>/<model>/<workflow>/<scenario>/<form>/<repetition>/`, as the README's [Reading the report](README.md#reading-the-report) section lists them. The rubric reads:

- `session.json`: the exit status, the `result` message and the verdict, whose `divergence` is the first index where `actual` departs from `expected`, and whose `actions` name the elements whose action is done;
- `trace.log`, each `trace-<section>.log`, `actions/` and `subagents.json`: what the session left;
- `transcript.jsonl` and `stderr.log`: what the agent read, wrote, ran and dispatched;
- the session's form as the run gave it, rebuilt from `workflows/<workflow>/` with the `pf` the run used, and its `scenarios.toml`.

### By Class

Each class the [scorer](score.py) defines, and `errored`:

| Class | `miss` when | `defect` when | `unclear` when |
| --- | --- | --- | --- |
| `missing_action` | The element's or dispatched section in the session's form names the file and value the scorer reads, and the transcript, the sub-agent's included, writes no such file or another value. | The form states another file or value than the scorer reads, `answers.txt` holds no answer the dispatched section can take, or the transcript writes the right value and `actions/` lacks it. | The transcript's writes cannot be matched to the record. |
| `unfinished` | The session ended on its own before the path's end: its `result` message claims completion, asks a question or gives up, and its exit status is not `timeout`. | The session was cut off while progressing: its exit status is `timeout` or its `result` names its session cap, with the transcript still walking elements; or its trace went to a file other than `trace.log`. | The session timed out with no progress the transcript shows. |
| `invented_element` | The name entered at `divergence` is no heading of the session's form, written though the form spells the element as the path does. | The session's form spells that element as the session wrote it, so the form and the path disagree. | The name is close to a heading in a way neither the form nor the instruction settles. |
| `loop_miscount` | `inputs/` holds the scenario's value, the loop's decision in the form reads it as the path does, and the session looped otherwise. | The input as written, or the decision as the form states it, gives the count the session walked. | The decision's wording admits both counts. |
| `wrong_branch` | `inputs/` holds the scenario's value and the deciding section, in the session's form, sends that value down the path's branch. A `linked` session that did not open the rule document is a miss. | The form, or a `linked` rule document, sends that value down the branch the session took. | The condition's wording admits both branches. |
| `skipped_element` | The form links each omitted element from the one before it, and the session jumped past them. | The form gives no way to the omitted elements from where the session stood, as a misplaced group or `subst` pair would. | The transcript shows the omitted elements read but not traced. |
| `invalid_transition` | The form draws no edge to the element entered, and the session stepped back, repeated an element or went on past a terminal one. | The form draws the edge the session took. | The transcript shows a retry the agent did not explain. |
| `undispatched` | The transcript holds no `Agent` prompt naming a dispatched section's bundle file or authored reference, or holds them in another order, while the form states the dispatch. | The transcript holds those prompt targets in the scenario's order and `subagents.json` omits or reorders them. | A prompt's target cannot be matched to the form's files or authored references. |
| `sequential_set` | The transcript starts the set's members across more than one assistant message. | The transcript starts them in one message and `subagents.json` records them apart. | The stream's message boundaries are absent. |
| `unrelayed_question` | The sub-agent's report in the transcript opens with a question, and the session went on without starting it again with the answers. | `subagents.json` reads the return otherwise than the report inside the transcript's hand-back frame holds it. | The report's text is cut off. |
| `premature_dispatch` | The session's form states the target's brief, the transcript starts the sub-agent before any write of the brief's file with its value, as a session that read the brief's lead content and not the child sections it links does, and the sub-agent's own calls find that file absent or holding another value and write `absent` or that value. | The transcript writes the brief's file with its value before the start, and the sub-agent read it and wrote it, or `actions/` holds another value than the transcript wrote; or the form states no brief, or another file than the scenario's `brief`, for the target. | The sub-agent's calls neither read the brief's file nor show where its value came from. |
| `missed_run` | A run a `[[scenario.run]]` table states for an agent is in neither that agent's `commands` in `subagents.json` nor the transcript's shell calls, while the session's form states the line, link or guide run it bundles on a step the path reached. | The transcript's shell calls make that run and `subagents.json` omits it or gives it to another agent; or the form states no line, link or guide run for it on the path. | The transcript's shell calls are cut short, or a command's words cannot be split to read its references. |
| `unstated_run` | An agent's `commands` run `pf` on a reference no `[[scenario.run]]` table states for it, as on a line whose step does not hold for the scenario's `inputs/`, and the form states no such line on the path. Or they make a malformed `pf` call the form states nowhere: one with options but no entry, as `pf -o .` is; one with an entry or option the bundler refuses, a stray or repeated `--pick` among them; or one whose words cannot be split, as one with an unclosed quote or heredoc is. | The form states that reference on the path and the tables omit it, or the form states that call, which no table can; the reference is a stated one spelled in a way the scorer does not match; the bundler accepts a call the scorer reads as invalid usage, as a `pf` call whose heredoc runs to the end of the input, which the shell runs with a warning, is; or the harness, not the agent, ran the command. | The step's condition admits reaching the line either way. |
| `misordered_run` | The agent made every stated run, the transcript's shell calls make them in the order its `commands` record, and the form's steps reach their lines in the tables' order. | The transcript's shell calls make them in the tables' order and `subagents.json` records another; or the form's steps reach the lines in another order than the tables state. | One assistant message holds several of the runs, so their order is not settled. |
| `read_source` | A path in `reads` in `subagents.json` names a document of the form's sources, and the transcript's read calls open it. | The transcript opens no such document and `subagents.json` records one, or the path names a bundle `pf` wrote that the scorer reads as a source. | A read call's path cannot be matched to a file of the workspace. |
| `errored` | Never: the session entered no element. | The `result` text or `stderr.log` names the cause: a refusal, a spent or expired login, an unknown model or flag, a crash, a provider error. | Neither names a cause. |

### Dispositions File

The run writes each disposition to `results/<run-id>/dispositions.json`, mapping the session's place, `<model>/<workflow>/<scenario>/<form>/<repetition>`, to its `disposition` and the `evidence` that decided it:

```json
{
  "claude-haiku-5-5/preset-selection/title-selected/tree/3": {
    "disposition": "miss",
    "evidence": "inputs/change.txt holds code; Receive sends code to Assess; the session entered Edit"
  }
}
```

The [report](report.py) lists every failing session under Failing Sessions with the disposition the file gives it, `untriaged` where it gives none, and refuses a disposition outside the three or an entry naming a session that did not fail. Rewrite the report once the file is complete:

```bash
uv run --project src --frozen python evals/diagram-following/report.py evals/diagram-following/results/<run-id>
```

A run is committed only when its report lists no `untriaged` session and no `defect` or `unclear` one.

## Stop Rules

Every runbook below holds these, beside its own:

- **Before the first session.** The run starts only once its runbook's budget and cost cap are set from a recorded shakedown. A preflight refusal, a missing harness binary or a missing provider key stops it before it spends.
- **During the run.** The run's spend so far is every landed session's `cost_usd`, summed:

  ```bash
  jq -s 'map(.cost_usd // 0) | add' evals/diagram-following/results/<run-id>/*/*/*/*/*/session.json
  ```

  When it reaches the cost cap, the run's process is ended and nothing is committed. A harness reporting no cost is held to its token budget alone.
- **After the run.** A `refused` run, a run failing on carried context, and a run whose triage gives any `defect` or `unclear` disposition commit nothing.

### Repeating a Stopped Run

A run id owns both `evals/diagram-following/results/<run-id>` and `<eval-root>/workspaces/<run-id>`. Either existing path refuses a run before bundling or starting a session. After its escalation is settled, inspect those two exact paths and remove both before repeating the whole run:

```bash
ls -ld evals/diagram-following/results/<run-id> <eval-root>/workspaces/<run-id>
rm -rf evals/diagram-following/results/<run-id> <eval-root>/workspaces/<run-id>
```

Use the eval root the stopped run recorded; its default is `~/projects/eval/prosiform`. Keep the stopped attempt's spend in the shakedown's aggregate allowance when its directories are removed.

## MVP Proof

The live proof of the feature workflows, run by [I10:E05](https://github.com/m2ux/prosiform/issues/594) W01.

| Item | Value |
| --- | --- |
| Harness | Asked at the start of the run: `claude`, `cursor` or `opencode`. |
| Model | Asked at the start of the run: any model the chosen harness reaches. |
| Workflows | `preset-selection,group-placement,subst-redirect,section-entry,section-composition,declared-inclusion` |
| Forms | The default `--forms`; the feature workflows are written in `bundle` and `tree`, so each scenario takes those two. |
| Repetitions | 5 |
| Sessions | 150: fifteen scenarios, two forms, five repetitions. |
| Session cap | 420 000 tokens: the shakedown's largest session, 206 458 tokens, doubled and rounded up to the next 10 000. |
| Token budget | 63 000 000 tokens: 150 times the session cap. |
| Cost cap | USD 2: 150 times the shakedown's mean session cost of USD 0.004123, doubled and rounded up to the next dollar. |
| Committed | `report.json` as `evals/diagram-following/mvp-proof.json`, with its `dispositions.json` read into it. `baseline.json` is untouched. |

```bash
make eval-diagrams HARNESS=<harness> ARGS='--models <model> --workflows preset-selection,group-placement,subst-redirect,section-entry,section-composition,declared-inclusion --repetitions 5 --session-budget-tokens 420000 --budget-tokens 63000000 --run-id mvp-proof'
```

The run's own stop rule: where its harness or model differs from the shakedown's below, it first repeats the shakedown on its own, records it here, and takes its session cap, token budget and cost cap from that.

### Shakedown

One repetition of every feature scenario in each form, on the harness and model the user named for it. Its measured tokens and cost set the proof's session cap, token budget and cost cap above.

| Item | Value |
| --- | --- |
| Harness | `claude`, named by the user on 2026-11-03. |
| Model | `claude-haiku-5-5`, named by the user on 2026-11-03. |
| Spending cap | USD 5 for every live run of the shakedown together. |
| Sessions | 30: fifteen scenarios, two forms, one repetition. |
| Session cap | 400 000 tokens: a session's tokens count its cache reads, so a feature session records over 100 000, past the runner's 60 000 default. |
| Estimate | USD 0.80: 30 sessions at the committed baseline's mean of USD 0.027 a session, its USD 4.01 over 150 sessions. |
| Run | `mvp-proof-shakedown`, 2026-11-03: `completed`, all 30 sessions started and passed, with no failing session to triage. Each session carried a managed plugin's hook response, which the run counts from its transcript. |
| Measured | USD 0.123701 in all, USD 0.004123 a session; 3 593 668 tokens, 119 789 a session, the largest 206 458. These set the proof's session cap, token budget and cost cap above. |

```bash
make eval-diagrams HARNESS=claude ARGS='--models claude-haiku-5-5 --workflows preset-selection,group-placement,subst-redirect,section-entry,section-composition,declared-inclusion --repetitions 1 --session-budget-tokens 400000 --budget-tokens 12000000 --run-id mvp-proof-shakedown'
```

## Baseline

The baseline over the hardened corpus, run by [I10:E00](https://github.com/m2ux/prosiform/issues/403) W02 and shaken down by E00 W04.

| Item | Value |
| --- | --- |
| Harness | `opencode` |
| Model | `openrouter/deepseek/deepseek-v4.1-flash-1017`, named by the user on 2026-11-04. |
| Workflows | The baseline workflows: the default `--workflows`. Edge workflows are selected explicitly for the composition-edge run. |
| Forms | The default `--forms`: each workflow in every form it is written in that the opencode harness runs. |
| Repetitions | 5 |
| Sessions | The matrix's cells times 5, as the run prints them before its first session. |
| Session cap | Set by E00 W04's shakedown, by the proof's rule: its largest session tokens, doubled and rounded up to the next 10 000. |
| Token budget | The sessions times the session cap. |
| Cost cap | Set by E00 W04's shakedown: the sessions times its mean session cost, doubled and rounded up to the next dollar, USD 2 a session at the fifth run's USD 0.007449. The run starts only once the user approves it. |
| Committed | `baseline.json`, written by `report.py --write-baseline`; the run's `report.md` as `evals/diagram-following/report.md`; and the run's measured cost in the README. |

```bash
make eval-diagrams ARGS='--session-budget-tokens <session cap> --budget-tokens <token budget> --run-id baseline'
uv run --project src --frozen python evals/diagram-following/report.py evals/diagram-following/results/baseline --write-baseline
```

### Shakedown

One repetition of every cell of the default matrix, on the baseline's harness and model. Its measured tokens and cost set the baseline's session cap, token budget and cost cap above, and the runner's default session cap and `EVAL_BUDGET_TOKENS` beside them.

| Item | Value |
| --- | --- |
| Harness | `opencode` |
| Model | `openrouter/deepseek/deepseek-v4.1-flash-1017`, named by the user on 2026-11-04. |
| Spending cap | USD 5 for every live run of the shakedown together. |
| Sessions | 74: the default matrix's 74 cells on this harness, one repetition. |
| Session cap | 2 830 000 tokens: the fifth run's largest session, 1 414 151 tokens, doubled and rounded up to the next 10 000. |
| Token budget | 209 420 000 tokens: 74 times the session cap. |
| Estimate | USD 0.57: 76 sessions at the fifth run's mean of USD 0.007449 a session. |
| Run | `baseline-shakedown`, 2026-11-03: at a 400 000-token session cap, stopped at 56 of 74 sessions, USD 0.304038 spent, on a `defect`: every dispatch session failed on the harness's reading of the sub-agent stream, escalated as [#632](https://github.com/m2ux/prosiform/issues/632). It sets no cap. |
| Check | `foreground-check`, 2026-11-03: `dispatch-question` and `dispatch-set` in `bundle-set`, one session each, on the harness #632 corrects: both `unfinished`, each a `defect` of the dispatch scenarios, escalated as [#637](https://github.com/m2ux/prosiform/issues/637). |
| Second run | `agent-pick-shakedown-2`, 2026-11-12, on #727's instruction: all 4 sessions started, none passed, USD 0.025455 spent over 808 191 tokens, on a `defect` of `pf`'s guide: `unknown-kind-held` resolved the bundle's `Route` link from the bundle's folder, as the guide told it, found no file there, and opened the router's source, escalated as [#728](https://github.com/m2ux/prosiform/issues/728) and corrected by [#729](https://github.com/m2ux/prosiform/pull/729). `epic-picked` and `initiative-picked`, each taking `read_source` while picking the scenario's kind, and `task-picked`, taking `unfinished` after one step whose only output was a read written as text, are each a `miss`. It sets no cap. |
| Fourth run | `baseline-shakedown-2`, 2026-11-04, on #650's decisions and the corpus beginning every workflow at `Entry` and ending it at `Exit`: all 74 sessions started, USD 0.536773 spent, 7 passed. 67 failed `wrong_branch` at divergence 0, each omitting the entry and exit states the scenarios require, because the instruction still forbade tracing "the diagram's start or stop marker". A `defect` of the instruction, not the corpus; it sets no cap. |
| Fifth run | `baseline-shakedown-3`, 2026-11-04, on the instruction corrected to trace a clicked marker: all 74 sessions started, 71 passed, USD 0.551214 spent over 20 815 533 tokens, the largest session 1 414 151 and the mean 281 291. Every charted form passed in full; the three failures are `authored` sessions that named `workflow.md#<heading>` where their step links `review.md`, `plan.md` or `draft.md`, each triaged `miss`. These set the baseline's session cap, token budget and cost cap below, and the runner's default session cap and `EVAL_BUDGET_TOKENS` beside them. |

```bash
make eval-diagrams HARNESS=opencode ARGS='--models openrouter/deepseek/deepseek-v4.1-flash-1017 --repetitions 1 --session-budget-tokens 2830000 --budget-tokens 215080000 --run-id baseline-shakedown'
```

## Edge Run

The edge workflows on every harness carrying a shell, run by [I10:E04](https://github.com/m2ux/prosiform/issues/579) W14 and shaken down by E04 W16. The edge workflows arrive with E04's earlier rows.

| Item | Value |
| --- | --- |
| Harnesses | `cursor` and `opencode`: one run each. |
| Model | The model this runbook records for the baseline, as each harness names it. |
| Workflows | The edge workflows E04 adds. |
| Forms | The forms the edge workflows are written in: `bundle-set`, and `bootstrap` for a bootstrapping skill. |
| Repetitions | 5 |
| Sessions | Per harness, the cells the run prints times 5. |
| Session cap | Set by E04 W16's shakedown, by the proof's rule. |
| Token budget | The sessions times the session cap, per harness. |
| Cost cap | Set by E04 W16's shakedown, by the proof's rule, per harness. `cursor` reports no cost, so its run is held to its token budget. |
| Committed | Each harness's `report.json` as `evals/diagram-following/composition-edges-<harness>.json` and its `report.md` beside it. `baseline.json` and `mvp-proof.json` are untouched. |

```bash
make eval-diagrams HARNESS=<harness> ARGS='--models <model> --workflows <edge workflows> --forms bundle-set,bootstrap --session-budget-tokens <session cap> --budget-tokens <token budget> --run-id composition-edges-<harness>'
```

## Agent-Pick Run

The `agent-pick` [deferral scenarios](README.md#deferral-scenarios) on the baseline's harness and model, run and shaken down by [I15:E01](https://github.com/m2ux/prosiform/issues/709) W06. The workflow's sources sit in each session's directory beside its bundle, as they do in a real setup, so the run measures whether an agent that comes across them keeps to what `pf` prints and writes; a session that opens one takes `read_source`, a `miss`.

| Item | Value |
| --- | --- |
| Harness | `opencode` |
| Model | `openrouter/deepseek/deepseek-v4.1-flash-1017`, named by the user on 2026-11-04. |
| Workflows | `agent-pick` |
| Forms | `bundle-set`, the one form the workflow is written in. |
| Repetitions | 5 |
| Sessions | 20: four scenarios, one form, five repetitions. |
| Session cap | 820 000 tokens: the fourth shakedown run's largest session, 408 196 tokens, doubled and rounded up to the next 10 000. |
| Token budget | 16 400 000 tokens: 20 times the session cap. |
| Cost cap | USD 1: 20 times the fourth shakedown run's mean session cost of USD 0.007211, doubled and rounded up to the next dollar. Approved by the user on 2026-11-12. |
| Committed | `report.json` as `evals/diagram-following/agent-pick.json`, with its `dispositions.json` read into it, and its `report.md` as `evals/diagram-following/agent-pick.md`; the run's measured cost in the README. `baseline.json`, `report.md` and `mvp-proof.json` are untouched. |

```bash
make eval-diagrams HARNESS=opencode ARGS='--models openrouter/deepseek/deepseek-v4.1-flash-1017 --workflows agent-pick --forms bundle-set --repetitions 5 --session-budget-tokens 820000 --budget-tokens 16400000 --run-id agent-pick'
```

### Shakedown

One repetition of each agent-pick scenario, on the run's harness and model, at the baseline's session cap. Its measured tokens and cost set the run's session cap, token budget and cost cap above.

| Item | Value |
| --- | --- |
| Harness | `opencode` |
| Model | `openrouter/deepseek/deepseek-v4.1-flash-1017`, named by the user on 2026-11-04. |
| Spending cap | USD 1 for every live run of the shakedown together. |
| Sessions | 4: four scenarios, one form, one repetition. |
| Session cap | 2 830 000 tokens: the baseline's session cap. |
| Token budget | 11 320 000 tokens: 4 times the session cap. |
| Estimate | USD 0.03: 4 sessions at the baseline shakedown's mean of USD 0.007449 a session. |
| Run | `agent-pick-shakedown`, 2026-11-12: all 4 sessions started, none passed, USD 0.03219 spent over 908 675 tokens, on a `defect` of the instruction: `epic-picked` and `unknown-kind-held` took `read_source` after the instruction told them the documents the entry was bundled from sat in their directory, escalated as [#726](https://github.com/m2ux/prosiform/issues/726) and corrected by [#727](https://github.com/m2ux/prosiform/pull/727). `initiative-picked`, tracing from `Classify` though the bundle draws `Entry` first, and `task-picked`, bundling `states/classify.md#classify`, which no line states, are each a `miss`. It sets no cap. |
| Second run | `agent-pick-shakedown-2`, 2026-11-12, on #727's instruction: all 4 sessions started, none passed, USD 0.025455 spent over 808 191 tokens, on a `defect` of `pf`'s guide: `unknown-kind-held` resolved the bundle's `Route` link from the bundle's folder, as the guide told it, found no file there, and opened the router's source, escalated as [#728](https://github.com/m2ux/prosiform/issues/728) and corrected by [#729](https://github.com/m2ux/prosiform/pull/729). `epic-picked` and `initiative-picked`, each taking `read_source` while picking the scenario's kind, and `task-picked`, taking `unfinished` after one step whose only output was a read written as text, are each a `miss`. It sets no cap. |
| Third run | `agent-pick-shakedown-3`, 2026-11-12, on #729's guide: all 4 sessions started, none passed, USD 0.025175 spent over 790 926 tokens, on a `defect` of the instruction: `epic-picked` and `unknown-kind-held` took `wrong_branch` at divergence 0, each omitting `Entry`, the bundle's clicked start marker, while the bundle-set instruction lacked the clicked-marker tracing rule the other forms' instructions carry, escalated as [#730](https://github.com/m2ux/prosiform/issues/730) and corrected by [#731](https://github.com/m2ux/prosiform/pull/731). `initiative-picked` and `task-picked`, each taking `read_source` while picking the scenario's kind, are each a `miss`. It sets no cap. |
| Fourth run | `agent-pick-shakedown-4`, 2026-11-12, on #731's instruction: `completed`, all 4 sessions started, none passed, each failure triaged `miss`, every session tracing the scenario's path and picking its kind. `epic-picked`, `initiative-picked` and `task-picked` took `read_source`, opening the router's or the states' sources; `unknown-kind-held` took `missed_run`, listing the alternatives with a `pf` run on `reference/work-kind.md` under the pick token, without the line's `#route`. |
| Measured | USD 0.028844 in all, USD 0.007211 a session; 1 010 089 tokens, 252 522 a session, the largest 408 196. These set the run's session cap, token budget and cost cap above. |

```bash
make eval-diagrams HARNESS=opencode ARGS='--models openrouter/deepseek/deepseek-v4.1-flash-1017 --workflows agent-pick --forms bundle-set --repetitions 1 --session-budget-tokens 2830000 --budget-tokens 11320000 --run-id agent-pick-shakedown-4'
```

## Fork-Dispatch Run

The record of the run [#978](https://github.com/m2ux/prosiform/issues/978) made against the released `pf` 0.43.0: the `dispatch-set`, `dispatch-beside` and `dispatch-per-value` scenarios in the two forms they had then, `bundle-set` and `fork`, each session given its bundle set alone with `--bundles-only`. The two forms differed only in how a set was stated: a `⫽` link in `bundle-set`, a chart of a fork bar, `⇉` flows and a join bar in `fork`. Each form's pass rate and its `sequential_set` count said whether an agent started a set's members together from the chart alone. `dispatch-depth` was left out, pending [#979](https://github.com/m2ux/prosiform/issues/979), the second-hop hand-over its shakedown sessions failed on. The result gated [#976](https://github.com/m2ux/prosiform/issues/976)'s retirement of `⫽`. The run held the [stop rules](#stop-rules), and each failing session took its disposition from the [triage rubric](#triage-rubric) before anything was committed.

| Item | Value |
| --- | --- |
| Harness | `claude` |
| Model | `claude-haiku-5-5`, named by the user on 2026-12-09. |
| Workflows | `dispatch-set,dispatch-beside,dispatch-per-value` |
| Forms | `bundle-set,fork`, the forms of `pf` 0.43.0, each session given its bundle set alone with `--bundles-only`. |
| Repetitions | 5 |
| Sessions | 30: three scenarios, two forms, five repetitions. |
| Session cap | 750 000 tokens: the shakedown's largest session, 370 423 tokens, doubled and rounded up to the next 10 000. |
| Token budget | 22 500 000 tokens: 30 times the session cap. |
| Cost cap | USD 1: 30 times the shakedown's mean session cost of USD 0.011326, doubled and rounded up to the next dollar, approved by the user on 2026-12-09. |
| Committed | `report.json` as `evals/diagram-following/fork-dispatch.json`, with its `dispositions.json` read into it, and its `report.md` as `evals/diagram-following/fork-dispatch.md`; each form's pass rate and failure classes, and the run's measured cost, in the README. |
| Run | `fork-dispatch`, 2026-12-09, at `8ae538e88`: all 30 sessions started, 21 passed, USD 0.326402 spent over 7 489 448 tokens. `fork` passed 13 of 15, failing on `unstated_run` 2, its tests sub-agent running `pf` on its own bundle; every fork session started each set's members together. `bundle-set` passed 8 of 15, failing on `invented_element` 4, the `⫽ Dispatch Set` heading appended as an element, `sequential_set` 2, `per-row-set`'s rows started one message apart, and `missing_action` 1, the plan sub-agent writing no `actions/plan.txt`. Each failure is triaged `miss`. |

The command the run used:

```bash
make eval-diagrams HARNESS=claude ARGS='--models claude-haiku-5-5 --workflows dispatch-set,dispatch-beside,dispatch-per-value --forms bundle-set,fork --repetitions 5 --session-budget-tokens 750000 --budget-tokens 22500000 --run-id fork-dispatch --bundles-only'
```

### Shakedown

One repetition of each scenario in each form, on the run's harness and model, at the MVP proof shakedown's session cap. Its measured tokens and cost set the run's session cap, token budget and cost cap above.

| Item | Value |
| --- | --- |
| Harness | `claude` |
| Model | `claude-haiku-5-5`, named by the user on 2026-12-09. |
| Sessions | 12: six scenarios, two forms, one repetition. |
| Session cap | 400 000 tokens: the MVP proof shakedown's cap on this harness and model. |
| Token budget | 4 800 000 tokens: 12 times the session cap. |
| Spending cap | The Claude harness's USD 0.50 a session, USD 6 at most for the 12. |
| Run | `fork-dispatch-shakedown`, 2026-12-09, at `449b6c189`: `completed`, all 12 sessions started, 4 passed, each failure triaged `miss`. Every set started together in both forms: `review__source` and `review__tests`, beside `plan__work`'s own start, and one `classify__finding` start per row, alpha, beta and gamma. `bundle-set` passed `parallel-set` and `per-row-set`; `set-beside-a-dispatch` took `unstated_run`, its source sub-agent running `pf` on its own bundle file. `fork` passed `parallel-set` and `set-beside-a-dispatch`, tracing the bars as `Fork` and `Join`; `per-row-set` took `read_source`, its session opening the form's sources beside the bundle. `dispatch-depth` failed in both forms on the agent's chains: a sub-agent at the second or third hop returned without starting the next, `undispatched`, or the session stopped at `Query` asking for the answer `answers.txt` holds, `unfinished`; the fork form's divide sub-agent started `east` and `west` together from its chart. |
| Measured | USD 0.135911 in all, USD 0.011326 a session; 3 233 842 tokens, 269 487 a session, the largest 370 423. These set the run's session cap, token budget and cost cap above. |

The command the shakedown used:

```bash
make eval-diagrams HARNESS=claude ARGS='--models claude-haiku-5-5 --workflows dispatch-set,dispatch-beside,dispatch-depth,dispatch-per-value --forms bundle-set,fork --repetitions 1 --session-budget-tokens 400000 --budget-tokens 4800000 --run-id fork-dispatch-shakedown'
```

## Hand-Over Run

The record of the run [#979](https://github.com/m2ux/prosiform/issues/979) made before [#977](https://github.com/m2ux/prosiform/pull/977) retired `⫽`: the `dispatch-depth`, `dispatch-set` and `dispatch-beside` scenarios in the two forms they had then, `bundle-set` and `fork`, each session given its bundle set alone with `--bundles-only`. Every dispatcher handed its sub-agent the fixed line its build's guide stated, and every bundle opened with a run-pf line naming its next heading in text. `dispatch-depth`'s pass rate said whether a sub-agent two or three hops down followed the bundle it was handed; `dispatch-set`'s and `dispatch-beside`'s `unstated_run` count said whether a sub-agent ran `pf` on its bundle's own section. The run held the [stop rules](#stop-rules), and each failing session took its disposition from the [triage rubric](#triage-rubric) before anything was committed.

| Item | Value |
| --- | --- |
| Harness | `claude` |
| Model | `claude-haiku-5-5`, named by the user on 2026-12-09. |
| Workflows | `dispatch-depth,dispatch-set,dispatch-beside` |
| Forms | `bundle-set,fork`, the forms before #977, each session given its bundle set alone with `--bundles-only`. |
| Repetitions | 5 |
| Sessions | 50: five scenarios, two forms, five repetitions. |
| Session cap | 1 440 000 tokens: the shakedown's largest session, 718 249 tokens, doubled and rounded up to the next 10 000. |
| Token budget | 72 000 000 tokens: 50 times the session cap. |
| Cost cap | USD 2: 50 times the shakedown's mean session cost of USD 0.014981, doubled and rounded up to the next dollar, approved by the user on 2026-12-09. |
| Run | `hand-over`, 2026-12-09: `completed`, all 50 sessions started, 46 passed. Its build's guide stated the fixed line as `Follow the bundle at <path>`, and every recorded start's prompt opens with it. `bundle-set` passed 22 of 25, 88%, failing on `invented_element` 3, the `⫽ Dispatch Set` heading appended as an element; `fork` passed 24 of 25, 96%, failing on `unfinished` 1. `three-hop-chain` and `three-hop-set` passed 10 of 10, `three-hop-question` 9 of 10; `three-hop-set` started `east` and `west` together in all 10 sessions, and `three-hop-chain` and `three-hop-question` dispatch one bundle at each hop, so neither starts a set. No session took `unstated_run`. Each failure is triaged as a miss in `dispositions.json`. |
| Measured | USD 0.747824 in all, USD 0.014956 a session; 18 808 308 tokens, 376 166 a session. |
| Committed | `report.json` as `evals/diagram-following/hand-over.json`, with its `dispositions.json` read into it, and its `report.md` as `evals/diagram-following/hand-over.md`; each form's pass rate and failure classes, each three-hop scenario's `together` result, and the run's measured cost, in the README. |

The command the run used:

```bash
make eval-diagrams HARNESS=claude ARGS='--models claude-haiku-5-5 --workflows dispatch-depth,dispatch-set,dispatch-beside --forms bundle-set,fork --repetitions 5 --session-budget-tokens 1440000 --budget-tokens 72000000 --run-id hand-over --bundles-only'
```

### Shakedown

One repetition of each scenario in each form, on the run's harness and model. Its measured tokens and cost set the run's session cap, token budget and cost cap above.

| Item | Value |
| --- | --- |
| Harness | `claude` |
| Model | `claude-haiku-5-5`, named by the user on 2026-12-09. |
| Sessions | 10: five scenarios, two forms, one repetition. |
| Session cap | 750 000 tokens: the fork-dispatch run's cap on this harness and model. |
| Token budget | 7 500 000 tokens: 10 times the session cap. |
| Spending cap | The Claude harness's USD 0.50 a session, USD 5 at most for the 10. |
| Stopped attempts | `hand-over-shakedown`, USD 0.126751: both `three-hop-question` sessions took `unfinished`, triaged `defect`, since the bundle-set instruction the `bundle-set` and `fork` forms took named no `answers.txt`. `hand-over-shakedown-2`, USD 0.152518, after the instruction named it: a `three-hop-chain` and a `three-hop-question` session took `unfinished`, triaged `defect`, since `dispatch-depth`'s dispatched sections stated no action and the election no options, so sub-agents asked what to count and an answer of "the second option" selected nothing. Each section now writes a file under `actions/` its trace names. |
| Run | `hand-over-shakedown-3`, 2026-12-09: `completed`, all 10 sessions started, all 10 passed. Each three-hop scenario passed in both forms; in `three-hop-set`, `east` and `west` started together in both forms. No session took `unstated_run`. |
| Measured | USD 0.149813 in all, USD 0.014981 a session; 3 721 031 tokens, 372 103 a session, the largest 718 249. These set the run's session cap, token budget and cost cap above. The three attempts spent USD 0.429082 together. |

The command the shakedown used:

```bash
make eval-diagrams HARNESS=claude ARGS='--models claude-haiku-5-5 --workflows dispatch-depth,dispatch-set,dispatch-beside --forms bundle-set,fork --repetitions 1 --session-budget-tokens 750000 --budget-tokens 7500000 --run-id hand-over-shakedown-3 --bundles-only'
```

## Dispatch-Brief Run

The `dispatch-brief` [brief scenarios](README.md#brief-scenarios) in both their forms, on the baseline's harness and model, run and shaken down by [#784](https://github.com/m2ux/prosiform/issues/784). The two forms differ only in where the target's `Contract` section reaches the dispatching agent, so each form's pass rate and its `premature_dispatch` count say what a brief published ahead of its dispatch changes. Each `Contract` section is a brief whose lead content links its `Given`, `Leaves` and `Answers` sub-sections by fragment and has the agent act on them before dispatching, and the value the sub-agent copies lives in `Given` alone, so a session that dispatched on the lead alone is `premature_dispatch`. The run holds the [stop rules](#stop-rules), and each failing session takes its disposition from the [triage rubric](#triage-rubric) before anything is committed.

| Item | Value |
| --- | --- |
| Harness | `opencode` |
| Model | `openrouter/deepseek/deepseek-v4.1-flash-1017`, named by the user on 2026-11-04. |
| Workflows | `dispatch-brief` |
| Forms | `bundle-set,briefed`, the two forms the workflow is written in. |
| Repetitions | 5 |
| Sessions | 20: two scenarios, two forms, five repetitions. |
| Session cap | 530 000 tokens: the shakedown's largest session, 260 255 tokens, doubled and rounded up to the next 10 000. |
| Token budget | 10 600 000 tokens: 20 times the session cap. |
| Cost cap | USD 5, approved by the user on 2026-11-18. Where the shakedown's mean session cost, doubled, puts 20 sessions above USD 5, the run waits for the user to approve a cap set from that mean: 20 times it, doubled and rounded up to the next dollar. |
| Committed | `report.json` as `evals/diagram-following/dispatch-brief.json`, with its `dispositions.json` read into it, and its `report.md` as `evals/diagram-following/dispatch-brief.md`; each form's pass rate and failure classes, and the run's measured cost, in the README. `baseline.json`, `report.md`, `mvp-proof.json` and `agent-pick.json` are untouched. |
| Run | `dispatch-brief`, 2026-11-18, at `4cbd9db52`: all 20 sessions started, 5 passed, USD 0.116679 spent over 3 583 711 tokens. `briefed` passed 3 of 10, failing on `unstated_run` 4 and `read_source` 3; `bundle-set` passed 2 of 10, failing on `unstated_run` 5 and `read_source` 3; no session in either form took `premature_dispatch`. Each failure is triaged `miss`: the `unstated_run` sessions ran `pf` on a bundle file, a published dispatch link, a source section, a directory or no entry, none of which a line of the form states, and the `read_source` sessions opened the workflow's sources beside the bundles. |

```bash
make eval-diagrams HARNESS=opencode ARGS='--models openrouter/deepseek/deepseek-v4.1-flash-1017 --workflows dispatch-brief --forms bundle-set,briefed --repetitions 5 --session-budget-tokens 530000 --budget-tokens 10600000 --run-id dispatch-brief'
```

### Shakedown

One repetition of each scenario in each form, on the run's harness and model, at the baseline's session cap. Its measured tokens and cost set the run's session cap and token budget above, and test its cost cap.

| Item | Value |
| --- | --- |
| Harness | `opencode` |
| Model | `openrouter/deepseek/deepseek-v4.1-flash-1017`, named by the user on 2026-11-04. |
| Spending cap | USD 1 for every live run of the shakedown together. |
| Sessions | 4: two scenarios, two forms, one repetition. |
| Session cap | 2 830 000 tokens: the baseline's session cap. |
| Token budget | 11 320 000 tokens: 4 times the session cap. |
| Estimate | USD 0.06: 4 sessions at the baseline's mean `bundle-set` session cost of USD 0.01477, over 384 021 tokens a session. |
| Run | `dispatch-brief-shakedown`, 2026-11-18, at `4cbd9db52`: `completed`, all 4 sessions started, 1 passed, each failure triaged `miss`: `ledger-brief` and `payroll-brief` in `briefed`, and `payroll-brief` in `bundle-set`, took `read_source`, opening the workflow's sources beside the bundles. |
| Measured | USD 0.024484 in all, USD 0.006121 a session; 800 977 tokens, 200 244 a session, the largest 260 255. These set the run's session cap and token budget above; 20 sessions at the mean, doubled, come to about USD 0.25, inside the USD 5 cap. |

```bash
make eval-diagrams HARNESS=opencode ARGS='--models openrouter/deepseek/deepseek-v4.1-flash-1017 --workflows dispatch-brief --forms bundle-set,briefed --repetitions 1 --session-budget-tokens 2830000 --budget-tokens 11320000 --run-id dispatch-brief-shakedown'
```
