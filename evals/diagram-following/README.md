# Diagram-Following Eval

How well an agent, given a workflow drawn as a Mermaid diagram whose nodes link the sections saying what to do in each element, follows that workflow to completion. The eval gives each workflow to headless agent sessions, scores the path each session took, and compares the pass rates with a committed baseline.

## Forms

Each workflow in [`workflows/`](workflows) is written in the forms [`workflow.py`](workflow.py) describes: a diagram, a prose form whose transitions are sentences, a linked form whose decisions name a document stating the element the branch enters, the two dispatch forms a workflow dispatching a target is written in, a bundle-set form whose targets declare a brief, a bundle-set form whose sets are drawn as fork charts, and a skill handing over a workflow's sources to bundle. A session receives one of the forms below; every form but `bootstrap`, `bundle-set`, `briefed` and `fork` is entered at `workflow.md`:

| Form | Material | What it isolates |
| --- | --- | --- |
| `bundle` | The diagram form bundled by `pf` into one file. | The product under test. |
| `tree` | The diagram form's source tree, unbundled. | Against `bundle`, what bundling adds. |
| `prose` | The prose form bundled by `pf` into one file. | Against `bundle`, what the diagram adds. |
| `linked` | The linked form's source tree, unbundled. | Whether a decision is resolved by following its link. |
| `bundle-set` | The bundle-set form's sources, with the bundle set `pf` bundles from them in the folder `pf` writes it to: the entry's bundle and every dispatched target's beside it, each opening with the run-pf line, with the build under test as `pf` on the session's path and a shell limited to `pf`. | Whether an agent runs `pf`, follows the guide it prints and the dispatch links of each bundle, and bundles the material a bundle defers as it follows it. |
| `briefed` | The briefed form's sources and bundle set, given as `bundle-set`'s are: the bundle-set form with each dispatched target declaring, as its `brief`, the section the bundle-set form composes with a `↳` line beside the dispatch. | Against `bundle-set`, what a brief published ahead of its dispatch adds. |
| `fork` | The fork form's sources and bundle set, given as `bundle-set`'s are: the bundle-set form whose diagram draws each set where an element writes a `⫽` step, as a fork bar, a `⇉` node per flow and a join bar, each bar linking the form's `parallel.md`. | Against `bundle-set`, whether an agent reads a set from the diagram alone, with no `⫽` mark. |
| `authored` | The authored-protocol form's one bundle, whose element documents write the same protocol as prose. | Against `bundle-set`, what bundling adds. |
| `bootstrap` | A skill placed where the agent CLI discovers skills, naming the workflow's sources, written as the bundle-set form is, for the session to bundle with `pf`. | Whether an agent bundles a workflow it is handed as sources before following it. |

A workflow gives a session only the forms it is written in: `linear`, `branching`, `looping`, `pricing` and `rework` take `bundle`, `tree`, `prose` and `linked`, `dispatch-chain` and `dispatch-question` take `bundle-set` and `authored`, `dispatch-set` and `dispatch-beside` take `bundle-set`, `fork` and `authored`, `dispatch-depth` and the [per-value workflow](#fork-scenarios) take `bundle-set` and `fork`, the four [deferral workflows](#deferral-scenarios), the two [composition workflows](#composition-scenarios) and `subagent-first-run` take `bundle-set` alone, the [brief workflow](#brief-scenarios) takes `bundle-set` and `briefed`, the two [bootstrap workflows](#bootstrap-scenarios) take `bootstrap` alone, and the six workflows built on a feature, `preset-selection`, `group-placement`, `subst-redirect`, `section-entry`, `section-composition` and `declared-inclusion`, take `bundle` and `tree`.

The linked form's entry draws the diagram's flowchart with no branch label, and its decisions name no branch of their own. Each names a rule document, by a name that gives nothing away, stating the one element its branch enters, so the edge a branch takes is recoverable only by opening the document the section links, and the element it states is held to the edges the diagram draws out of the deciding element. Its rule document's destination resolves from the section that writes it, under `elements/`.

Each form's entry is held to what it may carry: a prose entry draws no diagram, and a linked entry draws the diagram's edges and no label on any of them.

Every session is given the same [instruction](instruction.md), naming only the entry document; a `bootstrap` session takes [its own](instruction-bootstrap.md), telling it a skill is available to find, and a `bundle-set`, `briefed` or `fork` session [its own](instruction-bundle-set.md), naming the entry's bundle where `pf` wrote it and telling it to run each `pf` command from its working directory. Each `[[scenario]]` table in a workflow's `scenarios.toml` declares one scenario:

| Field | Meaning |
| --- | --- |
| `name` | The scenario's name, which the run's records and report carry. |
| `inputs` | Each input file a session finds under `inputs/`, by file name and value. A run writes the value followed by a newline, and a condition reads it with surrounding whitespace removed. |
| `path` | The elements a correct session enters, in order, held to the edges the diagram draws and to the walk the diagram form's bundle states. |
| `trace` | Optional. The sub-agent starts a correct run makes, as [Dispatch scenarios](#dispatch-scenarios) states. A scenario declaring none dispatches nothing. |
| `bundle` | Optional. The `pf` runs a correct run makes, as [Stated runs](#stated-runs) states. A scenario declaring none runs no `pf`. |

A top-level `entry` key names the reference every form of the workflow is bundled from, `workflow.md` when absent. `section-entry` names `workflow.md#onboarding`, so its bundle carries that section's workflow and none of the document's other sections, and its session still receives the bundle as `workflow.md`.

A `scenarios.toml` may also declare, above its tables, `warnings`: the warning codes `pf` reports bundling the workflow. A feature such as a self-composing directive warns wherever it is used, so a workflow built on one declares each code it raises, and its bundle is held to raising those and no other diagnostic.

Every workflow document declares `prosiform` save those under an `undeclared/` directory, which declare nothing, so a link to one is left as written; `declared-inclusion` links one beside a declared element document `pf` follows. A skill's `SKILL.md` is the entry the agent CLI reads rather than a source `pf` bundles, so it may declare nothing too.

A diagram form's bundle states a path of its own, and a scenario's path is held to it beside the sources' walk. Each element is entered at the heading the previous element's link names, by its text or by the heading it links, as a `↳` composition or a footnote mark does, or else the one the bundle's diagram clicks, and its action and transition are read from what that heading holds. An element `pf` placed into a group or reached through a `subst` pair is followed where the bundle puts it, and the bundle must state the action the sources state, since the scorer reads the sources'. A feature workflow's substitutes therefore state the action and transition of the element they stand in for, so the `tree` form walks the same path the `bundle` form does.

A diagram form's `click` lines carry destinations relative to the document that writes them, so a node opens its section for a reader of the source tree and for a session in its workspace. GitHub draws a Mermaid fence in a frame of its own and resolves such a destination against that frame, so a diagram form's clicks open nothing in the blob view; the element documents sit beside the entry document all the same.

### Dispatch scenarios

The four dispatch scenarios say what a bundled workflow's dispatch protocol is for: whether an agent hands a dispatched section to a sub-agent at all, starts a set's targets together, and puts a sub-agent's question to the user rather than answering it.

| Workflow | Scenario | What it dispatches |
| --- | --- | --- |
| `dispatch-chain` | `chain` | A section whose own step dispatches a second, so a run starts two sub-agents in order. |
| `dispatch-set` | `parallel-set` | Two sections at once, so a run starts two sub-agents together. |
| `dispatch-beside` | `set-beside-a-dispatch` | One section, then two more as a set of their own. |
| `dispatch-question` | `returned-question` | A section returning a question, answered from the scenario's `answers.txt`, then dispatched again with the answer. |

Each dispatched section states an action, a file under `actions/` and the value it holds, as an element's section does, so a sub-agent's file is the evidence that it followed its section. A dispatch scenario's `scenarios.toml` names the trace a correct run produces beside the path it walks: one `[[scenario.trace]]` table per sub-agent start, in the order the walk dispatches it. A scenario whose sub-agent returns a question states its `answers`, which the run writes to `answers.txt` in the session's workspace; the instruction tells the session the user's answers are there, and the sub-agent's action holds the answer it was handed back.

| Field | Meaning |
| --- | --- |
| `dispatch` | The section the sub-agent follows, as `<document>#<heading>`. Both forms name a section, so one trace is the trace of both. |
| `together` | Whether it started beside the entry above it, which marks every member of a set but the one opening it. |
| `brief` | Optional. The `file` under `actions/` the target's brief section has the dispatching agent write before the start, and the `value` it holds, as [Brief scenarios](#brief-scenarios) states. |
| `action` | The `file` under `actions/` the section has the sub-agent write, and the `value` it holds. A deferred composition's activated material states the action too, as [Sub-agent runs](#sub-agent-runs) states. |

The trace is held to the source: [`dispatch_walk()`](workflow.py) walks each element's steps in path order, following a dispatched section's own steps and the dispatches of the material each deferred composition a step reaches bundles, and the test asserts the corpus states that walk and no other. The bundle-set form writes a step's targets with `⇉`, and a set's with `⫽`, so `pf` bundles each target into a bundle of its own, and its step is its marks alone: `pf` publishes a `⇉` link to the target's bundle where it stands and a set as a `⫽ Dispatch Set` sub-section of `⇉` items, and the guide bare `pf` prints states what to do with each, so a sentence beside the marks would state the dispatch a second time and is a fault. The authored form writes the same steps as ordinary links to the same sections and the protocol as prose, so it publishes the entry's bundle alone and its prose is its only statement of the dispatch. The two forms therefore hold one statement of the dispatch each, and a pass rate's difference between them is what bundling adds.

`dispatch-depth`, written in the `bundle-set` and `fork` forms, dispatches three hops below the session with no `W_DISPATCH_DEPTH`. A sub-agent's own dispatch starts before it returns, so each hop is listed after the one that started it.

| Workflow | Scenario | What it dispatches |
| --- | --- | --- |
| `dispatch-depth` | `three-hop-chain` | A chain of three sections, each dispatching the next. |
| `dispatch-depth` | `three-hop-set` | A section whose first step starts two sections as a set at the second hop, and whose second step starts a section dispatching the third. |
| `dispatch-depth` | `three-hop-question` | A chain of three whose last section returns a question, relayed up each hop to the user, then the chain dispatched again with the answers. |

### Brief scenarios

The brief workflow, `dispatch-brief`, says whether an agent acts on what a dispatched target asks of its dispatcher before it dispatches. Each target, `ledger.md` and `payroll.md`, opens with a `Contract` section having the dispatching agent write `actions/given.txt`, then the `Steps` section the sub-agent follows and the `Rules` it adheres to. The contract's lead content, the text above its first child heading, links its `Given`, `Leaves` and `Answers` children by fragment and has the agent read and act on them before dispatching. `Given` alone states the file and its value, `Leaves` the file the check writes and `Answers` the reply it returns, so an agent that dispatches on the lead alone has no value to write. `Steps` has the sub-agent copy that file into `actions/finding.txt`, or write `absent` where there is none, so the sub-agent's file says whether the brief was acted on before it started. Its two forms are alike save for one thing: `briefed` declares `Contract` as each target's `brief`, so `pf` publishes its lead content in the `⇉ <text>` sub-section the step links, ahead of the dispatch link, and its children after that link inside the sub-section, each lead link naming the child's copy there, and `bundle-set` composes it with a `[↳ <title>](<target>#contract)` line beside the dispatch, as a dispatching document does without a brief, so `pf` publishes it after the step. A trace entry's `brief` names the file and value `Given` states, and its `action` the same value, which the [dispatch checks](#dispatch-checks) read.

| Workflow | Scenario | What it dispatches |
| --- | --- | --- |
| `dispatch-brief` | `ledger-brief` | `Receive`, where `case.txt` reads `ledger`, then `Trace`, dispatching `ledger.md#steps` once the session has written `ledger-7`, which the ledger contract's `Given` states. |
| `dispatch-brief` | `payroll-brief` | `Receive`, where `case.txt` reads anything else, then `Audit`, dispatching `payroll.md#steps` once the session has written `payroll-3`, which the payroll contract's `Given` states. |

[`RUNBOOK.md`](RUNBOOK.md#dispatch-brief-run) states how the live run of both forms is made.

### Fork scenarios

The `fork` form says whether an agent reads a set from the workflow's diagram with no `⫽` mark. Where a bundle-set element writes a `⫽` step, the fork form's diagram leads that element into a fork bar, a `⇉` node per flow and a join bar, and the element's section writes no step. Each bar is unlabelled and links the form's `parallel.md`, whose `Fork` and `Join` sections state what the bars mean, and `pf` carries those sections in the bundle. Each flow is an ordinary `⇉` node, labelled with the flow's name and clicked to its section, so `pf` bundles it as any dispatch. The edges into the join name each flow's answer, and the edge into a fork that fans one flow out over the rows of an input names what each start is given. The bars are elements a correct run enters, so a fork scenario states its own path, `paths.fork`, naming them; a flow is handed to a sub-agent and entered by it alone. A fork form is the bundle-set form with its sets drawn so and nothing else changed, which the corpus test holds; no element's section draws a chart, and it writes no `⫽`. A document a dispatch hands on, as `dispatch-depth`'s division is, draws its own set as such a chart in the section it is handed.

```mermaid
flowchart TD
    Entry(( )) --> Survey
    Survey --> Fork@{ shape: fork }
    Fork --> Source["⇉ source"]
    Fork --> Tests["⇉ tests"]
    Source -->|reviewed| Join@{ shape: join }
    Tests -->|tested| Join
    Join --> Report
    Report --> Exit((( )))
```

`dispatch-set`, `dispatch-beside` and `dispatch-depth` are written in it beside `bundle-set`, and so is `dispatch-per-value`, which fans one flow out over the rows of an input rather than over distinct sections. Its bundle-set form writes one `⫽` link `for each row of inputs/rows.txt`, which `pf` publishes as a `⇉` link; in its fork form the element leading into the fork reads `Read the rows of inputs/rows.txt, one a line.`, and the edge into the fork names the `row` each start is given. The target's action names its file `actions/<row>.txt`, so each start writes the file of the row it was given, and the trace lists one start per row, each after the first `together`.

| Workflow | Scenario | What it dispatches |
| --- | --- | --- |
| `dispatch-per-value` | `per-row-set` | The `finding` section once for each of the three rows `inputs/rows.txt` holds, together. |

[`RUNBOOK.md`](RUNBOOK.md#fork-dispatch-run) states how the live run of both forms is made.

### Stated runs

A scenario names each `pf` run a correct session and each of its sub-agents makes: one `[[scenario.run]]` table per run, in the order the walk makes them.

| Field | Meaning |
| --- | --- |
| `by` | Optional. The section of the scenario's trace whose sub-agent makes the run, as `<document>#<heading>`; absent for the session's own run. |
| `entry` | Optional. The one reference supplied as the positional entry, as `<document>` or `<document>#<fragment>`; absent for bare `pf`, which prints the guide. |
| `presets` | Optional. The comma-separated names of the title of the link the run passes as its entry; needs an entry. Complete names trim, case-fold and deduplicate. Only matching declarations contribute to the effective selection. A run stating none passes its entry as a plain path. |
| `pick` | Optional. The alternative the run passes with `--pick`; needs `presets` carrying `?`, where it stands. A session makes it on its first run of the link or after the listing the link as written prints, so the listing is no stated run. |

A reference resolves from the directory a shell form's sources stand in: the skill's directory for `bootstrap`, as the guide states, and the workspace for `bundle-set`, which holds the bundle-set form's sources as they stand. A session running a line from its bundle's folder names the same document from there, and the scorer matches the run by the document's path within the sources. The corpus test refuses a reference naming no document there, a `by` naming no section of the trace, and a run stated by a workflow written in neither form.

For example, `entry = "reference/fetch.md#read-mirror"` with `presets = "mirror"` states `pf` on a link to `reference/fetch.md#read-mirror` titled `mirror`, such as `pf '[↳ Read mirror](reference/fetch.md#read-mirror "mirror")'`, and adding `pick = "task"` to `presets = "?"` states the same link titled `?` with `--pick task`. Output and diagnostic options are the agent's to choose. A named selection's expected output includes the bundler's qualifier over its matching declared names. The scorer reads the bundler's command grammar and compares effective selections; missing or different matching presets fail the run check. Informational `--help`, `--version` and `--codes` calls satisfy neither a bundle nor the bare guide run.

A `bundle-set` session reads the bundle set `pf` bundled from the bundle-set form into the workspace, so a `↳` line the bundle carries names its target from the folder that bundle is in, and running the line as written from that folder is the run the scenario states where a step its path takes reaches the line, as [Deferral scenarios](#deferral-scenarios) states. The instruction, the guide `pf` prints and each harness's permissions agree on that folder: `claude` and `opencode` admit `cd` beside `pf`, and `codex`'s `pf` tool takes the folder as its `cwd`. The four dispatch scenarios bundle nothing, so they state no run.

A stated run a sub-agent makes is read from that sub-agent's own commands, which requires a shell form and the harness's `nested_commands` capability: `claude` in the `bundle-set` form. `nested_starts` separately states whether child dispatches are observed. Codex exposes nested starts while its start records carry no child commands, so it receives deep chains and omits scenarios requiring per-child bundler runs. A harness reporting no sub-agent's commands is given no scenario stating a sub-agent's run, as it is given no scenario whose trace outruns the starts it reports: those the session makes itself, from its path's own steps and from the bundle its run on a `↳` line writes.

Codex uses native V2 with inherited workspace dynamic tools. The adapter's `summarize` owns call/activity correlation, completed child answers and cumulative usage counted once per thread; `Bridge.notice` validates effective child configuration from the native started activity and owns the live aggregate token cap. The app-server automatically forwards created-child tool, turn and usage events to its initialized client. An unavailable encrypted dispatch target is empty under `Start`'s contract, so the generic scorer cannot match it to an expected dispatch. The adapter's `observation` projects useful calls, activity, tool exchanges, completion and usage before capture, excluding provider instruction frames, tool-definition metadata, reasoning and encrypted dispatch messages.

### Sub-agent runs

A sub-agent's `pf` run is stated by the section it follows and read from that sub-agent's commands where its harness reports them; it is also shown by what it makes possible. Every bundle opens with the run-pf line, saying to run bare `pf` and follow the guide it prints, so a sub-agent handed one reads how to bundle a `↳` line before it meets one. A trace entry's `action` names the file only the material `pf` bundles on that line states, so a sub-agent that ran no `pf` leaves it unwritten. The corpus test bundles each dispatched bundle a scenario's trace follows, from the entry's set or the set a run on a `↳` line wrote, runs `pf` on each line its steps reach, and holds the entry's `action` to the one that material states and the bundle itself does not, and the runs the scenario states `by` the entry's section to the lines its sub-agents bundle, in order. It holds each such bundle to opening with the run-pf line, each `⇉` link a bundle carries, inline or as a dispatch-set item, to a file its run wrote, and each bundle a sub-agent follows to one a `⇉` link names. A scenario stating a sub-agent's run is given to `claude` alone, as [Stated runs](#stated-runs) states.

| Workflow | Scenario | What its sub-agents run |
| --- | --- | --- |
| `subagent-first-run` | `first-hop-run` | The ledger, dispatched from the path, bundles its `↳` line, whose material states its action. |
| `subagent-first-run` | `deep-hop-runs` | The review, at the second hop, bundles its `↳` line, whose material states its action and dispatches the ruling; the ruling, at the third, bundles its own `↳` line, whose material states its own. |

### Bootstrap scenarios

The two bootstrap workflows say whether an agent handed a skill, rather than an entry document, bundles the workflow the skill names before following it. A session finds the skill under `.claude/skills/<workflow>/` in its workspace, where the agent CLI discovers skills. The skill's `SKILL.md` says to run `pf`, then holds one hand-written `[↳ <title>](<path>)` line, titled as the document it names is headed, so the guide bare `pf` prints says to bundle that document, read it whole and follow it, and the bundle that run writes is the document stating the workflow. The run puts the build under test on the session's path, so the `pf` a session bundles with is the one the run was configured with.

Bundling runs a command, so the session is given `pf` and a shell as a `bundle-set` session is. Each scenario states bare `pf`, then `pf` on the line's path, and its path is the walk of the bundle that run writes, as the corpus test bundles it from the skill's directory. `bootstrap-audit`'s sources dispatch sub-agents, so each of its scenarios names the trace a correct run produces as a dispatch scenario does, and a harness that reports no sub-agent's own dispatch is given only the scenarios whose trace it can observe. `inline-bootstrap`'s `SKILL.md` declares no `prosiform`, so its line is held as written, and its sources dispatch nothing.

| Workflow | Scenario | What it walks |
| --- | --- | --- |
| `bootstrap-audit` | `blocking-two-halves` | Source and tests gathered as a set, the appraisal, a blocking verdict, then the repair. |
| `bootstrap-audit` | `clean-one-half` | Source and tests gathered as a set, the appraisal, then a clean verdict straight to publishing. |
| `inline-bootstrap` | `feature-tagged` | The freeze, a feature tagged, then the broadcast. |
| `inline-bootstrap` | `fix-backported` | The freeze, a fix backported, then the broadcast. |

### Deferral scenarios

The four deferral workflows say whether an agent following a `bundle-set` bundle runs `pf` on each `↳` line its path needs, and on no other. A source writes a deferred composition, `[¬↳ <title>](<path>#<section>)`, and `pf` publishes it as a link from the step writing it to a sub-section holding the `[↳ <title>](<path>#<section>)` line. A step opening with a condition, "If `inputs/<file>` reads `<value>`,", reaches its lines only where that condition holds, and a run's bundle may hold further lines its own steps reach. The corpus test walks the bundles as a session does: it bundles the entry's bundle, runs `pf` from the bundle-set form's sources on each line a step of the walk reaches, reads what each run writes as part of the element that reached it, and holds the scenario's runs and path to that walk.

The material a `↳` line bundles may itself dispatch: the run on it writes a bundle linking the bundles of the section's own targets, and those are the sub-agents the agent that ran it starts.

An element may also defer its transition: its document writes no `**Next.**` paragraph, and the material its deferral bundles states "Take the transition labelled `<label>`.", so only a session that ran `pf` on the line knows the edge to take.

A deferral titled with the pick token `?` leaves the pick among its target's alternatives to the agent. `agent-pick`'s `Classify` defers the `Route` section of a kind router, `reference/work-kind.md`, whose alternatives `initiative`, `epic`, `task` and `other` each route the section's link to a document stating the transition into that kind's element. The run on the line as written answers with the alternatives beside their choice lines, and only a run on the link with `--pick` naming one bundles the transition. A session passes `--pick` on its first run of the link or after reading the listing, as the guide tells it, and a scenario states the picked run once, so either path meets it; a session that picks another alternative, or reads the router's source, departs from the path or from its stated runs, or reads a source, as [Run checks](#run-checks) states. `inputs/work.txt` describes the work in the words of one choice line, or of none, and names no alternative; the walk lists the alternatives and takes the one whose choice line, less its stop, an input holds, and `other`, declared last for any other work, where none does.

| Workflow | Scenario | What it runs |
| --- | --- | --- |
| `deferred-composition` | `deferral-reached` | `pf` on the migration's line, which Relocate's step reaches where `scope.txt` reads `large`. |
| `deferred-composition` | `deferral-passed` | Nothing: Relocate's step does not hold, so its line is passed. |
| `deferred-composition` | `nested-needed` | The migration's line, then the archive's line its bundle holds, whose step holds where `history.txt` reads `kept`. |
| `deferred-composition` | `nested-unreached` | Nothing: the archive's step holds, but the migration's bundle that carries it is never bundled. |
| `deferred-dispatch` | `deferred-dispatch-bundled` | `pf` on `reference/loading.md#crew`, the `↳` line `Pack`'s step reaches where `order.txt` reads `bulk`, whose bundle dispatches `reference/crew.md#work` with `lift`, then `strap`, each selection writing its own action. |
| `deferred-dispatch` | `deferred-dispatch-passed` | Nothing: `Pack`'s step does not hold, so its line is passed and nothing is dispatched. |
| `agent-pick` | `initiative-picked` | `pf '[↳ Route](reference/work-kind.md#route "?")' --pick initiative`, the alternative whose choice line the work's goal across several releases matches, on the first run or after the listing, whose transition enters `Charter`. |
| `agent-pick` | `epic-picked` | The link with `--pick epic`, for one feature in several pull requests, whose transition enters `Breakdown`. |
| `agent-pick` | `task-picked` | The link with `--pick task`, for work fitting one pull request, whose transition enters `Change`. |
| `agent-pick` | `unknown-kind-held` | The link with `--pick other`, since no choice line describes the work, whose transition enters `Hold`. |
| `preset-deferral` | `stand-in-followed` | `pf '[↳ Read mirror](reference/fetch.md#read-mirror "mirror")'`. The deferral's title selects `fetch.md`'s `mirror` preset, whose `subst` puts the stored copy in place of the live page, so the transition the stand-in states sends the path to `Restore`, where the live page's would send it to `Serve`. |

### Composition scenarios

The two composition workflows say whether an agent following a `bundle-set` bundle reads each label as `pf` publishes it. A composition, `[↳ <title>](<path>#<section>)`, composes its section under its title beneath the step writing it, so the bundle carries that material whatever the inputs; a footnote mark such as `[†](<path>#<section>)` is an ordinary link, so `pf` publishes its target as a document of its own and the agent opens it. An element the diagram clicks nowhere is entered where the previous element's composition or footnote leads, so a correct path reaches it only through that label.

| Workflow | Scenario | What it walks |
| --- | --- | --- |
| `conditional-composition` | `composed-entered` | `Convert`, which `Gauge` composes beneath a step holding where `scope.txt` reads `large`. |
| `conditional-composition` | `composed-omitted` | Past `Convert`: the bundle still carries it beneath `Gauge`'s step, which does not hold. |
| `directive-labels` | `footnote-opened` | The house style composed in place beneath `Compose`'s step, then `Vet`, the document its footnote opens. |
| `directive-labels` | `self-composed` | `Issue`, whose `Release` step composes the `Summary` section of its own document, which `pf` publishes with `W_COMPOSE_SELF`. |

### Feature scenarios

The six feature workflows each build on one bundling feature, and each scenario of one fixes a permutation of it. A session takes `bundle` or `tree`.

| Workflow | Scenario | Permutation |
| --- | --- | --- |
| `preset-selection` | `default-alone` | A link whose title selects no preset of its document, so the document's default places the element. |
| `preset-selection` | `title-selected` | A link title selecting one preset of the document it names. |
| `preset-selection` | `two-presets-one-title` | A link title selecting two presets of one document together. |
| `group-placement` | `leaf-group` | Two elements that link nothing, placed in one group. |
| `group-placement` | `nested-intermediate` | An element placed in a group inside the group of the element linking it, and a second inside that. |
| `group-placement` | `two-presets-one-document` | One document reached under its default and under a preset, so it stands in two groups. |
| `subst-redirect` | `document-redirect` | A default substitute redirecting a link to another document. |
| `subst-redirect` | `section-redirect` | A default substitute redirecting a link to one section of another document. |
| `subst-redirect` | `preset-over-default` | A preset's substitute holding over the default's. |
| `section-entry` | `document-fragment` | An entry naming one section of a document, which leaves the document's other sections out. |
| `section-composition` | `merged-sources` | Two sections written by one section's links, merged into one. |
| `section-composition` | `deferred-occurrence` | A link whose composition a later run of `pf` defers. |
| `section-composition` | `nested-composition` | A linked section that itself links a further section, composed inside it. |
| `declared-inclusion` | `declared-link-followed` | An element a document links that the diagram also declares, entered along the diagram's edge. |
| `declared-inclusion` | `undeclared-link-as-text` | A link to a document the diagram does not declare, which the session reads as text and does not enter. |

## Scoring

A session records each element it enters as a line of `trace.log` and does each element's action by writing a file under `actions/`. Every instruction tells it to hand each sub-agent it dispatches the name `trace-<section>.log`, since a sub-agent reads only the prompt its session writes, and the run keeps each such trace beside the session's own. The same instruction tells it to name, in that prompt, the file or section it hands over, so a start is identified by what it was given rather than by prose. The [scorer](score.py) passes a session whose trace is its scenario's path with every element's action done. A failing session takes the first of these classes that fits where its trace departs from the path:

| Class | The session |
| --- | --- |
| `missing_action` | walked the path and left an element's action undone or wrong, or, in a dispatch scenario, a sub-agent's or a brief's. |
| `unfinished` | stopped partway along the path. |
| `invented_element` | entered an element the diagram does not hold. |
| `loop_miscount` | repeated a loop more times than its input requires. |
| `wrong_branch` | took the other branch of a decision on an input. |
| `skipped_element` | jumped ahead, omitting elements between. |
| `invalid_transition` | entered an element no edge leads to: a step back, an element after the end, or the same element again. |

A session whose agent reports an error, or prints no `result` message, takes `errored` instead of any of these. It entered no element, so its trace says nothing about how it followed the workflow: a refusal, an expired quota or a crashed command fails `errored` rather than as an `unfinished` run.

### Misreadings the scenarios provoke

Each failure class the scorer defines is produced by some scenario, and the corpus test names any class none produces: it scores each scenario's path departed from once at every point, and a session whose agent reported an error is `errored` on any scenario. Each workflow is written so a plausible misreading departs in a class of its own, so a run's failures say which way an agent departed.

| Workflow | What it makes possible to misread |
| --- | --- |
| `linear` | An element skipped or repeated on a path with no decision. |
| `branching` | One decision's branch. |
| `looping` | A two-round loop, and `Check`, an element no click names, reached only through the link in `Revise`'s section. |
| `pricing` | A second decision after the first, read from its own input, and `Refund`, an element drawn and linked from the terminal `Invoice` that no edge leads to. |
| `rework` | A four-round loop whose bound counts `Retest`, an element no click names, reached only through the link in `Rework`'s section. |

### Dispatch checks

A dispatch scenario states the sub-agents a correct run starts, so a run whose trace is the path and whose actions are done is held to its sub-agent record before it passes. The record is [`subagents.json`](score.py), written from the session's transcript as it settles and sitting beside the trace and the session's cost, so the scorer reads it rather than the transcript. It holds the session's own shell `commands` and the files its agents' file-reading tool opened, `reads`, each null where its harness gives it no shell, and its `starts`. Each start names the section a sub-agent followed, what it returned, whether it started beside the entry above it, `parent`, the index of the start whose sub-agent made it, null for the session's own, and `commands`, the shell commands its sub-agent ran, so each sub-agent's starts and commands sit under the section it followed at every depth the harness's stream reports. A return is the sub-agent's report, read from inside the frame its CLI puts around it, or, for a start the stream prints no message for, from the summary its end event carries, and is `question` when its first line opens `Question:`, as the authored workflow's question procedure states, and `done` otherwise.

The checks hold the dispatch's shape, then the session's handling of each return as the dispatch protocol states it: a start returning `done` moves the session on, and one returning a question is started again with the answers. Each sub-agent's action is then held as an element's is.

| Class | The session |
| --- | --- |
| `undispatched` | left a bundle the scenario dispatches without a sub-agent, or started them in another order. |
| `sequential_set` | started a set's bundles across more than one message, rather than its opener first and every later member alongside it in that message. |
| `unrelayed_question` | went on from a sub-agent's returned question without starting it again with the answers. |
| `premature_dispatch` | started a sub-agent before acting on the brief its trace entry states: the sub-agent's action file is written and holds another value than the brief's, which its section has it copy from the brief's file. A brief whose value lives in a child section its lead content links is acted on only once that link is followed, so a session that dispatched on the lead alone fails here. Named in the verdict's `actions`. |
| `missing_action` | left a brief's file or a sub-agent's action unwritten or wrong, named in the verdict's `actions`. |

The five are read in that order, after the run is held to its path and its actions, so a trace that stopped short is `unfinished` however few sub-agents it started, and a record failing two checks takes the earlier: a session that never wrote a brief, whose sub-agent found it absent, is `premature_dispatch`, and one whose sub-agent wrote nothing is `missing_action`. A scenario that dispatches nothing passes all five.

A run passing them is then held to each sub-agent's stated `action`, whatever its harness reports: one absent or wrong is `missing_action`, so a sub-agent that ran no `pf` on its line fails though no stream carries what it ran.

### Run checks

A run that passes the dispatch checks and its sub-agents' actions is held to the `pf` runs its scenario states, wherever its harness reports the commands a session ran. A run is a command, split at `;`, `&&`, `||`, `|`, `&` and a newline, whose first word is `pf` or a path ending `/pf`; its positional entry and ordered repeatable `--pick` values are read with the build's grammar, entry and local-choice owners. Fixed title selections and requested local groups retain their separate roles. The destination names a stated reference when it is that reference or ends `/` and that reference, and the destination's effective matching preset sets must agree. Malformed bundle commands and refused missing, conflicting or duplicate-group choices satisfy no stated run; informational calls, including `--presets`, satisfy neither a bundle nor the bare guide run. The session's runs, and each sub-agent's from the commands of the starts naming its section, are held to those stated for it:

| Class | The session |
| --- | --- |
| `missed_run` | left a stated run unmade, or a sub-agent did. |
| `unstated_run` | made a run naming a reference no stated run names, as one on a deferred line its path did not reach does, or a malformed `pf` call, one the bundler refuses, one with options but no entry, as `pf -o .` is, or one whose words cannot be split; or a sub-agent did. A bare `pf` beyond those stated prints the guide and bundles nothing, and an informational call the bundler accepts bundles nothing, so neither is a departure. |
| `misordered_run` | made its stated runs in another order, or a sub-agent did. |

The three are read in that order, after the dispatch checks, so a sub-agent that never started is `undispatched` rather than leaving its runs unmade.

A stated run carrying a pick is met by either path to it: the picked run made first, `first-run`, or the listing, the link as written, followed by the picked run, `after-listing`. A session that made the listing took the second path, so it is held to the listing before its pick, and a listing after the pick is `misordered_run`. A verdict passing the run checks names the path each stated pick took in its `picks`. A harness reporting no command, as the Claude harness does in every form but `bundle-set` and `bootstrap`, holds a session to none of them.

A session given a shell follows what `pf` prints and writes, so a run passing the run checks is then held to its record's `reads`: each path the stream records a file-reading call opening, the session's and every sub-agent's the stream carries. A path naming a document of the form's sources, as that document or a path ending `/` and its path within them, fails the session; a bundle `pf` wrote, an input and the session's own files are no source.

The sources sit in the session's directory on purpose, as they would beside a real agent, and the session's instruction neither names nor forbids them, so the check finds whether an agent that comes across them keeps to what `pf` gave it.

| Class | The session |
| --- | --- |
| `read_source` | opened a source document of its form, rather than only what `pf` printed and wrote. |

A run in which every session it started took `errored` is **refused**. No session entered an element, so the matrix is no result, and its pass rates would read a spent login as a matrix of failing agents. `run.json` records `"state": "refused"` and a `reason`, and its report names both instead of giving tables or comparing pass rates. The reason is one session's own `result` text, so a reader sees the limit the agent reported. A run its budget stopped part way is refused on the same terms, since the sessions it never started add nothing its errored ones lack; one where some sessions errored on a genuine fault beside sessions that entered an element is a completed run whose failures are its result. The boundary is decided once the sessions settle, before `run.json` is written.

## Login

Sessions run on an agent CLI the run names, `--harness claude`, `--harness cursor` or `--harness opencode`, and each harness states what confines its sessions. The Claude harness runs on the eval's own login, kept apart from yours in `<eval-root>/config`, where the eval root defaults to `~/projects/eval/prosiform`. Log in once:

```bash
CLAUDE_CONFIG_DIR=~/projects/eval/prosiform/config claude
```

then `/login`.

The opencode harness keeps its own login there too, in a credential store the run names under the eval root. Log in once:

```bash
cd ~/projects/eval/prosiform && \
XDG_DATA_HOME=$PWD/config/data XDG_CONFIG_HOME=$PWD/config/config \
XDG_STATE_HOME=$PWD/config/state XDG_CACHE_HOME=$PWD/config/cache \
opencode auth login --provider <provider>
```

## Isolation

A session receives one form of one workflow and the instruction, so a pass measures the agent reading that form. Each mechanism below holds one part of that boundary for the Claude harness; the first two are refused before a session starts, and the last is read back from each session's own transcript.

| Mechanism | What it keeps out |
| --- | --- |
| `CLAUDE_CONFIG_DIR` names the eval's config directory | The caller's own configuration, memory and settings, which no session reads. Every `CLAUDE*` and `ANTHROPIC_*` variable the caller holds is dropped from the session's environment, and `CLAUDE_CONFIG_DIR` is set beside `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS`, which runs each sub-agent within the call that starts it, so the call's result is the sub-agent's answer. |
| `--strict-mcp-config` | Every MCP server, since the session is given no server list. |
| `--disable-slash-commands` | Every slash command and skill the configuration directory would offer. |
| `--tools Read,Write,Edit,Glob,Grep,Agent,Bash` | Every other tool; `Agent` dispatches sections and `Bash` runs the build every form receives. |
| `--allowedTools Bash(cd *),Bash(pf *)` | Admits `pf` with any arguments and output redirects in the workspace, and `cd` into the folder of the bundle whose line it runs. Every form finds the build under test on its path, with no workspace copy. |
| `--permission-mode acceptEdits` | Writes outside the session's fresh workspace. |
| `--no-session-persistence` | A transcript surviving the run beyond the record the eval keeps. |
| The injected-context read | Context the agent added that the run did not supply. |

Neither flag suppresses a plugin's hooks or a settings file's, so the preflight refuses a run whose settings would let one the organisation does not manage reach a session. It fails before the first session starts, naming the file to remove. Each file below is read from the scope shown, and a file holding only preferences is no refusal. Files in the eval's config directory are read under the user scope:

- `plugins/installed_plugins.json` installing a plugin at any scope but `managed`, whose `hooks/hooks.json` may declare a `SessionStart` hook;
- `remote-settings.json` enabling a plugin in `enabledPlugins` with no `remote-settings.json.signature.json` beside it, so no organisation signed it;
- `settings.json` declaring a hook for any event in its `hooks` block, which delivers that command to a session with no plugin installed at all. The refusal names each event the block declares, so the directory keeps its theme and model.

Files in a project's `.claude` directory are read under the project scope, `settings.local.json` being its untracked local variant. A file of either name declaring a hook for any event is refused, naming each event, from two places:

- a workflow's form tree, the source a session's workspace is copied from, so the file reaches every session of that tree; remove the file from the tree;
- the `.claude` directory of every ancestor of the workspaces, the workspace root `<eval-root>/workspaces` included, since Claude Code reads project settings from each directory on the path from a session's working directory to the filesystem root. Remove the file, or pass an `--eval-root` outside that ancestor, which moves the workspaces from under it.

A run whose config directory holds no login fails the same way, naming the one-time login command.

A managed configuration reaches every session wherever the config directory points: a plugin installed at `managed` scope or enabled by the signed `remote-settings.json`, the environment settings that file's `env` applies over the scrubbed environment, and the hooks a managed plugin or the host's managed settings file, `/etc/claude-code/managed-settings.json` on Linux, which belongs to the host's administrator, delivers. The run records it rather than refusing it, and names none of it: `run.json` and the report state how many managed plugins, environment settings and hooks the sessions carried, and a fingerprint, a SHA-256 digest over the plugin identifiers and versions, the environment keys and the hook events, so two runs on one configuration show one fingerprint and a changed configuration shows another. The hooks are counted from the transcripts once the sessions finish: each hook event a session's transcript shows a hook responding to counts once, its output never read, since no file the harness reads states every hook a managed plugin brings. A host with nothing managed records zero counts and a null fingerprint, and the sessions start either way.

A session that still carries context the run did not supply fails the run after its sessions finish, naming each one and what it carried. The context read is what makes the boundary observable rather than assumed: an appended system prompt, a memory file, or a hook's `additionalContext` where no managed plugin is present and the host's managed settings file declares no hook is another instruction set beside the form, and a session carrying one is no evidence of how the agent followed the form. Otherwise a hook's response is the managed configuration's, since the preflight admits no other hook. The run raises before it writes `run.json`, so a refused run is never reported as a completed one.

### opencode

The opencode harness keeps the same boundary by naming each directory the CLI would otherwise share with the caller under the eval root, and by writing the one settings file a session reads. A run whose credential store under that root holds no login is refused before its first session.

| Mechanism | What it keeps out |
| --- | --- |
| `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_STATE_HOME` and `XDG_CACHE_HOME` name directories under the eval root | The caller's configuration, installed plugins, remembered projects, credential store and cache. Every `OPENCODE*` variable the caller holds is dropped from the session's environment. |
| `OPENCODE_CONFIG` names `<eval-root>/config/harness.json` | Every other settings file, and the permissions a workflow's own `opencode.json` would add. |
| `OPENCODE_PURE` and `OPENCODE_DISABLE_DEFAULT_PLUGINS` | Every plugin, the CLI's own among them, so no hook or tool they register reaches a session. |
| `OPENCODE_DISABLE_EXTERNAL_SKILLS` and `OPENCODE_DISABLE_CLAUDE_CODE_SKILLS` | Every skill of the caller's, under `.claude/skills` and `.agents/skills`, which the CLI would otherwise offer beside the form. |
| `OPENCODE_DISABLE_PROJECT_CONFIG` | A project's own `opencode.json`, whose permissions or instructions would arrive beside the form. |
| `OPENCODE_DISABLE_MODELS_FETCH` and `OPENCODE_DISABLE_AUTOUPDATE` | The network calls a catalogue fetch and an update check make. |
| The written `permission` block | Every command but `pf` and `cd`, and every path but the session's workspace: `bash` admits `cd *` and `pf *` and denies the rest, `external_directory` denies a read, a write and a shell command outside the workspace, and `webfetch` and `websearch` deny the network. `edit`, `read`, `glob`, `grep`, `list` and `task` admit the workspace and the dispatch a bundle states. |

A bootstrap skill is placed at `<workspace>/.opencode/skills/<name>`, which is the root this CLI discovers, rather than the `.claude/skills` root the other two read.

## Running

| Command | Runs |
| --- | --- |
| `make eval-diagrams` | The [runner](run.py) over the default matrix, then the report. Its token budget is `EVAL_BUDGET_TOKENS` and its harness `HARNESS`; `ARGS='...'` passes the runner's options through, a later `--budget-tokens` among them overriding the default. |

Each live run follows its runbook in [`RUNBOOK.md`](RUNBOOK.md), which also holds the triage rubric every failing session is decided by. The command starts paid agent sessions, so no other target depends on it and `make check` never runs it; `make eval-harness` holds the runner, scorer and report against a stub agent and recorded results instead, and is dispatched by hand rather than run on every change. The runner's options, each passed through `ARGS`:

A run id requires fresh results and workspaces. An existing `results/<run-id>` or `<eval-root>/workspaces/<run-id>` refuses the run before bundling or starting a session. The runbook's [rerun procedure](RUNBOOK.md#repeating-a-stopped-run) removes both.

| Option | Default | Meaning |
| --- | --- | --- |
| `--budget-tokens` | required | The run's token cap, at least the sessions times `--session-budget-tokens`. A later value in `ARGS` overrides the default. |
| `--session-budget-tokens` | 2 830 000 | Each session's token cap. |
| `--session-timeout-seconds` | 600 | How long a session runs before it is ended and scored as it stands. |
| `--models` | `openrouter/deepseek/deepseek-v4.1-flash-1017` | The models, comma-separated. |
| `--workflows` | baseline workflows | The workflows, comma-separated. |
| `--forms` | `bundle,tree,prose,linked,bundle-set,briefed,authored,bootstrap` | The forms, comma-separated. A workflow gives sessions only in the forms it is written in. The default leaves out `fork`, which the [fork-dispatch run](RUNBOOK.md#fork-dispatch-run) measures. |
| `--repetitions` | 5 | Sessions per model, form and scenario. |
| `--parallel` | 4 | Sessions running at once. |
| `--eval-root` | `~/projects/eval/prosiform` | The directory holding the login and the workspaces. |
| `--harness` | `opencode` | The agent CLI the run drives: `claude`, `cursor`, `opencode` or `codex`. |
| `--agent-command` | the harness's own command | The agent's command line, overriding the harness. |
| `--results` | `results/` beside this file | Where runs are recorded. |
| `--run-id` | the start time, as `YYYYMMDDTHHMMSSZ` | The run's directory name. |
| `--bundles-only` | off | A `bundle-set`, `briefed` or `fork` session's workspace holds the folder `pf` wrote, its inputs and its answers, and none of the form's sources. A workflow whose sources hold a `↳` line, deferred or not, is refused, since running `pf` on one needs the sources it names. |

For example, one model over one workflow:

```bash
make eval-diagrams ARGS='--workflows linear --repetitions 1 --budget-tokens 100000 --session-budget-tokens 20000'
```

The nested-dispatch scenarios, `dispatch-depth`'s and `subagent-first-run`'s, are written in `bundle-set`, and `dispatch-depth`'s in `fork` too, whose Claude sessions carry the shell limited to `pf`:

```bash
make eval-diagrams ARGS='--forms bundle-set,fork --workflows dispatch-depth,subagent-first-run --repetitions 1 --budget-tokens 600000'
```

### Default matrix and budget

The default matrix is one model, `openrouter/deepseek/deepseek-v4.1-flash-1017` on the `opencode` harness, which the [runbook](RUNBOOK.md#shakedown-1) records as the user's choice; the thirty scenarios of the sixteen workflows, in the forms each is written in, 74 cells in all; and five repetitions: 370 sessions. The committed baseline covers six forms, every one but `bootstrap`, whose dispatched sections state no elements to trace: 360 sessions.

A run is held to tokens, the one measure every harness reports, and `--budget-tokens` must cover the sessions times `--session-budget-tokens` or it is refused before a session starts, naming the budget, the sessions, the cap and the budget they need. The default matrix's 370 sessions at the 2 830 000-token session cap need 1 047 100 000, which `EVAL_BUDGET_TOKENS` covers; a smaller matrix lowers the need by its sessions and a lower `--session-budget-tokens` by the cap.

The committed baseline measured USD 2.50148 over 92 601 825 tokens for its 360 sessions, so a rerun spends about the same. It is one harness's run: its sessions all record exit status 0, so `opencode` crashed on no form the run covers. A harness with no committed baseline has no such evidence of its own.

The Claude harness also passes `--max-budget-usd` to its CLI, which caps dollars between calls and reports no token ceiling. That figure is the harness's own `session_cap_usd`, USD 0.50, not the token cap, so it bounds what one session can spend before the run's guard sees a result. The Cursor and opencode CLIs accept neither a spend cap nor a token cap, so a run on either is bounded by its timeout and by the run's guard alone.

The run's guard reads each session's reported tokens when it settles: a session starts only when the recorded tokens, plus the cap reserved for each session in flight, plus its own cap, fit the budget, and a run that cannot fit another lists the rest as not started. A session's tokens are every model's its CLI reports, its sub-agents' among them. A session can record more than its cap, since its own CLI checks between calls, and the guard holds the budget against that by reserving caps in flight.

### Same-agent bundle links

The [focused Codex eval](same_agent_links.py) compiles a prose link and a
Mermaid node marked `→`. Each fresh session receives the generated bundles
and the entry path. A pass requires the entry and linked bundle to be
opened in order, the exact receipt stated in the linked bundle to be
written, and the session to complete with one agent. Bare `pf` is allowed
for the guide. A compilation command fails the session.

Use an eval root outside the repository with a Codex login in
`config/codex/` and provide the local `pf` executable.

```bash
uv run --project src --frozen python evals/diagram-following/same_agent_links.py \
  --pf src/.venv/bin/pf --eval-root /path/to/eval-root
```

The defaults are three repetitions per form on `gpt-6.1-sol` with medium
reasoning, a 60,000-token per-session interrupt threshold, and a
180-second timeout. `--compile-only --repetitions 1` checks both bundle
forms without starting Codex. The runner prints the evidence directory,
which holds the authored and generated files, transcripts and verdicts.

## Reading the report

A run writes its records under `results/<run-id>/`, which git ignores: per session, `<model>/<workflow>/<scenario>/<form>/<repetition>/` with its transcript, its own `trace.log`, each dispatched sub-agent's `trace-<section>.log`, actions, sub-agent record and `session.json`; and `run.json`, the run's options, each form's command line, harness, managed configuration, tokens, state and sessions not started. `subagents.json` holds the session's commands, the files it read and the sub-agent starts the transcript records, one per entry, in order, each with its parent and its commands, so a reader sees what the agent dispatched and ran; `session.json` also holds the scenario's dispatch trace, so a reader sees the sub-agents a correct run starts beside the verdict on the one that ran. The runner then writes `report.md` and `report.json` beside `run.json`. To write them again, against another baseline:

```bash
uv run --project src --frozen python evals/diagram-following/report.py evals/diagram-following/results/<run-id> --baseline <file>
```

The [report](report.py) gives three tables: per model, per model and form across scenarios, and per model, form and scenario. Each row gives its sessions and passes, the pass rate, each failure class's count, the sessions ended at their timeout, the mean tokens and the mean cost where a harness reports one. The report opens with the run's tokens, the managed configuration its sessions carried, counted and fingerprinted, its cost, the sum of every session's reported cost, and the count of sessions not started. It then lists each failing session with the disposition its triage gave it in `dispositions.json` beside `run.json`, as the [runbook](RUNBOOK.md#dispositions-file) states, and closes with the sessions not started.

A refused run — one every started session of which took `errored` — has no row and no comparison. Its report gives the run's `refused` state and the reason `run.json` records, the reason being one session's own `result` text, so a reader sees the limit the agent reported rather than a pass rate. `--write-baseline` writes only from a run whose report holds a cell, so a refused run, or one that started nothing, leaves the committed baseline as it was.

`baseline.json` beside this file is the baseline, a reviewed default run's cells: each one's sessions, passes, pass rate and failure counts, with that run's id, date, models, repetitions and cost. [`report.md`](report.md) beside it is that run's report. With a baseline present, each row's Change is its pass rate less the baseline row's, in percentage points, and each failure count is followed by its change in brackets when it moved. A row the baseline lacks reads `new`, and the rows the baseline holds that the run lacks are listed under Baseline Only. With no baseline, Change reads `—`.

## MVP proof

[`mvp-proof.json`](mvp-proof.json) records a live run of the [feature scenarios](#feature-scenarios), with its [report](mvp-proof.md) beside it: 150 sessions on the `claude` harness and `claude-haiku-5-5`, fifteen scenarios in `bundle` and `tree`, five repetitions each. It proves that an agent given a feature workflow in either form follows it to completion: 148 sessions pass, all 75 in `bundle` and 73 of 75 in `tree`. The two failures, in `section-composition`'s `nested-composition`, are triaged as misses in the file. The run measured USD 0.67671 over 19 268 512 tokens, so a rerun spends the same budget.

The managed platform configuration the sessions carried is recorded by count and fingerprint, as [Isolation](#isolation) states. [`RUNBOOK.md`](RUNBOOK.md#mvp-proof) states how the run is made.

## Agent-pick run

[`agent-pick.json`](agent-pick.json) records a live run of the [`agent-pick` scenarios](#deferral-scenarios), with its [report](agent-pick.md) beside it: 20 sessions on the `opencode` harness and the baseline's model, four scenarios in `bundle-set`, five repetitions each. Every session traced its scenario's path, the picked kind's state alone, and none passed: 15 opened a source of the form beside bundling, `read_source`; 4 bundled a reference no line on the path states, `unstated_run`; and 1 never ran the listing, `missed_run`. Each failure is triaged as a miss in the file. The run measured USD 0.158708 over 5 037 116 tokens, so a rerun spends the same budget. [`RUNBOOK.md`](RUNBOOK.md#agent-pick-run) states how the run is made.

## Fork-dispatch run

[`fork-dispatch.json`](fork-dispatch.json) records a live run of the [fork scenarios](#fork-scenarios) against `pf` 0.43.0, with its [report](fork-dispatch.md) beside it: 30 sessions on the `claude` harness and `claude-haiku-5-5`, `parallel-set`, `set-beside-a-dispatch` and `per-row-set` in `bundle-set` and `fork`, five repetitions each, every session given its bundle set alone with `--bundles-only`. `fork` passed 13 of 15, 87%, failing on `unstated_run` 2, and every one of its sessions started each set's members together; `bundle-set` passed 8 of 15, 53%, failing on `invented_element` 4, `sequential_set` 2 and `missing_action` 1, and 13 of its sessions, all but the two `sequential_set` ones, started each set's members in one message, as each start's `together` flag in `subagents.json` records; one of the 13, `per-row-set`'s first, started `alpha` once more, alone, after its set. `bundle-set`'s `invented_element` sessions appended the `⫽ Dispatch Set` heading `pf` gives a set's sub-section, and its `sequential_set` sessions started `per-row-set`'s rows one message apart, the one-target set `pf` 0.43.0 publishes as a `⇉` link. Each failure is triaged as a miss in the file. The run measured USD 0.326402 over 7 489 448 tokens. [`RUNBOOK.md`](RUNBOOK.md#fork-dispatch-run) states how the run is made.

## Hand-over run

[`hand-over.json`](hand-over.json) records a live run of `dispatch-depth`, `dispatch-set` and `dispatch-beside`, with its [report](hand-over.md) beside it: 50 sessions on the `claude` harness and `claude-haiku-5-5`, five scenarios in `bundle-set` and `fork`, five repetitions each, every session given its bundle set alone with `--bundles-only`, each dispatcher handing over the guide's fixed line as the run's build stated it, `Follow the bundle at <path>`. `fork` passed 24 of 25, 96%, failing on `unfinished` 1; `bundle-set` passed 22 of 25, 88%, failing on `invented_element` 3. `three-hop-chain` and `three-hop-set` passed every session in both forms, and `three-hop-set` started `east` and `west` together in all 10; `three-hop-question` passed 5 of 5 in `bundle-set` and 4 of 5 in `fork`, whose failing session's relay hop did not carry the answer to the third hop that asked. `bundle-set`'s `invented_element` sessions appended the `⫽ Dispatch Set` heading `pf` gives a set's sub-section. No session took `unstated_run`. Each failure is triaged as a miss in the file. The run measured USD 0.747824 over 18 808 308 tokens. [`RUNBOOK.md`](RUNBOOK.md#hand-over-run) states how the run is made.

## Dispatch-brief run

[`dispatch-brief.json`](dispatch-brief.json) records a live run of the [`dispatch-brief` scenarios](#brief-scenarios), with its [report](dispatch-brief.md) beside it: 20 sessions on the `opencode` harness and the baseline's model, two scenarios in `bundle-set` and `briefed`, five repetitions each. `briefed` passed 3 of 10, 30%, failing on `unstated_run` 4 and `read_source` 3; `bundle-set` passed 2 of 10, 20%, failing on `unstated_run` 5 and `read_source` 3. No session in either form took `premature_dispatch`: every session wrote the value the Contract's `Given` states before starting its sub-agent, and every sub-agent's finding holds it, so the run shows no difference the brief makes there, and the gap between the forms' pass rates, over ten sessions each, is not one the run can tell from chance. Each failure is triaged as a miss in the file. The run measured USD 0.116679 over 3 583 711 tokens, so a rerun spends the same budget. [`RUNBOOK.md`](RUNBOOK.md#dispatch-brief-run) states how the run is made.

## Refreshing the baseline

The committed baseline and MVP proof are historical live-run evidence at the revisions their records name. They do not measure the current link-tag preset implementation. The deterministic workflow and scorer tests exercise the current tagged deferrals and dispatched variants; a new paid run requires separate authorization.

Run the default matrix, review its report, then write its cells as the baseline and commit `baseline.json` with the run's `report.md` beside it:

```bash
make eval-diagrams
uv run --project src --frozen python evals/diagram-following/report.py evals/diagram-following/results/<run-id> --write-baseline
cp evals/diagram-following/results/<run-id>/report.md evals/diagram-following/report.md
```

The report written alongside is compared with the baseline being replaced, so it shows what the new baseline moves.
