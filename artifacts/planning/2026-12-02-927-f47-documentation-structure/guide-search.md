# AC14: No Page Retells the Guide

`W` is the checkout `.worktrees/f47-documentation-structure`. The guide is `guide.txt`, the 74 lines `pf` prints with no arguments. The parts searched are "Following a bundle", "Symbol grammar" and "Bundling a link". The usage and exit-status lines are command-line facts `invocation.md` owns.

A page may say what `pf` does with a link and what the published bundle shows. It may not instruct an agent, or describe the rule an agent handles a mark by.

## Result

- No sentence or clause of the guide stands on any page. Of 77 phrases searched, 75 have no hit. The 2 with hits are fragments of 2 to 4 words inside other sentences, and each is judged below.
- Reading finds 5 passages near a guide rule. Two are held for a decision: the hand-over figure the plan requires, and one imperative sentence `checks/invocation.py` brackets with two required statements. Three are uncertain: each describes what an agent does, in a sentence whose subject is the feature and not the agent.

## Phrase search

Run from `W` as `scripts/sbx python3 evidence/phrases.py`. The script counts case-insensitive fixed-string matches over `docs/**/*.md` and `invocation.md`, with runs of whitespace read as one space, which is what `grep -rniF "<phrase>" docs invocation.md` counts for a phrase on one line. Its output is `evidence/phrase-hits.txt`.

### Following a bundle

| Phrase | Hits | Where |
| --- | --- | --- |
| `Read the bundle you were given and follow every instruction in it as written` | 0 | none |
| `follow every instruction in it` | 0 | none |
| `taking each link by the symbol grammar` | 0 | none |
| `the symbol grammar` | 0 | none |
| `A sub-agent handed a bundle follows it the same way` | 0 | none |
| `handed a bundle follows it` | 0 | none |
| `handing on each` | 0 | none |

### Symbol grammar: `↳`

| Phrase | Hits | Where |
| --- | --- | --- |
| `names a section to inline` | 0 | none |
| `bundle its destination with pf` | 0 | none |
| `read that bundle whole` | 0 | none |
| `keep it in context` | 0 | none |
| `follow it where the link stands` | 0 | none |
| `Do not open its source yourself` | 0 | none |
| `read the bundle pf writes` | 0 | none |

### Symbol grammar: `⇉`

| Phrase | Hits | Where |
| --- | --- | --- |
| `names a bundle to hand on` | 0 | none |
| `bundle to hand on` | 0 | none |
| `give a sub-agent the path of its file` | 0 | none |
| `the path of its file` | 0 | none |
| `which it reads there` | 0 | none |
| `the inputs the dispatching step states as given` | 0 | none |
| `states as given` | 0 | none |
| `continue with its answer` | 0 | none |
| `Do not open the bundle yourself` | 0 | none |
| `hand on its link` | 0 | none |
| `Do not check or redo its work` | 0 | none |
| `take its answer as given` | 0 | none |
| `answer as given` | 0 | none |
| `Hand over the path and those inputs alone` | 0 | none |
| `add no instruction, framing or reply form` | 0 | none |
| `framing or reply form` | 0 | none |
| `start its sub-agent on that model` | 0 | none |
| `on that model` | 0 | none |
| `as your harness does by default` | 0 | none |
| `harness does by default` | 0 | none |
| `points at a sub-section rather than at a bundle file` | 0 | none |
| `the text above its` | 0 | none |
| `are the bundle's brief` | 0 | none |
| `do what it asks of you before you hand the bundle on` | 0 | none |
| `before you hand the bundle on` | 0 | none |
| `hands the bundle on` | 0 | none |
| `handing it on` | 0 | none |
| `What it states the bundle takes is what you hand over` | 0 | none |
| `the bundle leaves or answers` | 0 | none |
| `is the sub-agent's work` | 0 | none |

### Symbol grammar: `⫽`

| Phrase | Hits | Where |
| --- | --- | --- |
| `marks a dispatch set` | 0 | none |
| `its section holds one set of bundles` | 0 | none |
| `one set of bundles` | 0 | none |
| `Give each bundle's file path to its own sub-agent at once` | 0 | none |
| `to its own sub-agent` | 0 | none |
| `sub-agent at once` | 0 | none |
| `one per value where that step applies to several` | 0 | none |
| `one per value` | 0 | none |
| `A failure cancels nothing` | 0 | none |
| `all failures return together` | 0 | none |

### Symbol grammar: `?`

| Phrase | Hits | Where |
| --- | --- | --- |
| `among a link's title tags` | 0 | none |
| `leaves each unresolved relevant group to you` | 0 | none |
| `unresolved relevant group` | 0 | none |
| `names one local group` | 0 | none |
| `Give one --pick per requested group` | 0 | none |
| `one --pick per requested group` | 0 | none |
| `listing one` | 2 | `docs/writing/briefs.md:227`, `docs/writing/operators.md:206`. Both say what the run writes: a sub-section "listing one line" or "one bundle" for each alternative. Allowed. |
| `for each alternative beside its choice line` | 0 | none |
| `hand on the one bundle whose choice line fits your work` | 0 | none |
| `choice line fits` | 0 | none |

### Bundling a link

| Phrase | Hits | Where |
| --- | --- | --- |
| `Run pf on a link in a bundle as written` | 0 | none |
| `on a link in a bundle` | 0 | none |
| `quoted as one argument` | 1 | `docs/glossary.md:59`. The link entry's definition: a command-line fact. Uncertain, row 3 below. |
| `from the folder that bundle is in` | 0 | none |
| `the folder that bundle is in` | 0 | none |
| `never on a` | 0 | none |
| `add one --pick naming the alternative that fits each requested group` | 0 | none |
| `the alternative that fits` | 0 | none |
| `if you know it` | 0 | none |
| `when pf lists the groups` | 0 | none |
| `Title tags layer the target's presets above default` | 0 | none |
| `layer the target's presets` | 0 | none |
| `presets above default` | 0 | none |

## Paraphrases found by reading

Read in full: `docs/writing/operators.md`, `dispatch.md`, `briefs.md`, `models.md`, `choices.md`, `composition.md`, `docs/getting-started.md`, `docs/glossary.md`, `invocation.md`. Every other page is searched with `grep -rniE "agent|hand(s|ed|ing)? (it |the bundle |them )?(on|over)|dispatcher" docs invocation.md` and each hit read.

### Held for a decision

| # | File and line | Text | Guide rule it retells | Why it is held |
| --- | --- | --- | --- | --- |
| 1 | `docs/writing/dispatch.md:33-34` and caption `:37` | "A->>S: the path of the dispatched bundle", "S->>S: follows the dispatched bundle", and "*Figure 1. `pf` Writes Both Bundles, and the Agent Hands the Sub-Agent the Path of the Second.*" | "give a sub-agent the path of its file, which it reads there" | The plan requires this figure on `writing/dispatch.md` ("The dispatch hand-over: agent, `pf`, sub-agent"). The plan and criterion AC14 pull against each other here. |
| 2 | `invocation.md:235` | "A failed run publishes nothing. Halt and surface its diagnostic; reading the sources itself is unsupported." | Exit status `1`: "report its diagnostics and go no further" | The sentence is an instruction to the agent in the imperative. `checks/invocation.py` requires the statements on either side of it: "A failed run publishes nothing" and "reading the sources itself is unsupported". |

Neither is resolved.

### Uncertain

| # | File and line | Text | Guide rule it is near |
| --- | --- | --- | --- |
| 1 | `docs/writing/briefs.md:3` and `:7` | "What a dispatched document tells the agent that dispatches it." and "Some of that document is meant for the agent doing the dispatching: an input to write down, a check to run first." Also `docs/README.md:68`: "What does an agent read before it hands a bundle to a sub-agent?" | the brief rule. These state the feature's purpose, which a Why section must. |
| 2 | `docs/glossary.md:67`, `docs/concepts.md:67` and `:81` | "is dispatched together and states no order"; "The target is handed over together with the other `⫽` links of its section."; "several at once" | "Give each bundle's file path to its own sub-agent at once" |
| 3 | `docs/writing/operators.md:177`; `docs/glossary.md:59` | "Run from the bundle's folder, the link is an entry `pf` takes as written."; "An entry reference given as a published link, quoted as one argument" | "Run pf on a link in a bundle as written, quoted as one argument, from the folder that bundle is in". These are command-line facts. |

### Read and judged allowed

- `docs/writing/dispatch.md:49`, `docs/README.md:69`, `docs/writing/models.md:3`: "the model its sub-agent starts on" and "Which model each dispatched stage starts on". They say what the published `on <model>` names. `models.md:157-158` says "The model is a dispatch setting, not prompt text. The run publishes it beside the link."
- `docs/glossary.md:64` and `:66`, `docs/concepts.md:66` and `:182`: "a sub-agent follows a link's material", "for a sub-agent to follow". They say who the dispatched bundle is for.
- `docs/writing/operators.md:38-39`, `docs/writing/briefs.md:86-87`, `docs/getting-started.md:130` and `:259-260`, `docs/running/bundles.md:94`, `invocation.md:18-27`: each says the guide exists, who reads it and that it holds the rules, and states none of them.
- `invocation.md:57`: "The operator marks opening a link's text direct the agent, and the run ignores them." It says what `pf` does with the marks.
- `docs/writing/presets.md:67-68`: "Selected presets layer over `default`." The guide's "Title tags layer the target's presets above default" names this rule of `pf`, which Presets owns.
- `docs/writing/choices.md:221-230`: what `--pick` admits, a command-line rule Choices owns.
- `docs/writing/operators.md:21-26`: the "What the bundle's reader sees" column gives the published link's form for each mark and no handling.
- `docs/running/bundles.md:179-185`: what an agent-facing wrapper checks. The guide states none of it.
- `docs/glossary.md:49`: "A dispatch selecting that preset carries it into the bundle writing the dispatch, around its dispatch line." It says what the run writes.
- `docs/writing/dispatch.md:48`: "A target can name a section the run carries into the bundle writing the dispatch, as Briefs states." It says what the run writes.
- `docs/writing/dispatch.md:167-168`: "A set states no order. Its lines stand in written order, and that order states no sequence." It says what the sub-section's lines state.
- `docs/writing/choices.md:72`: "A run of the published link accepts the answer as `--pick`, and that answer is its pick." `:219`: "`--pick` may be given on the first run of the link." Each says what the command line accepts.
- `docs/writing/choices.md:165`: "Refused. The run bundles every member of a dispatch set." It gives the refusal's reason as what the run does.
- `docs/writing/diagram-links.md:114`: "Its published text carries `⇉`, which marks a link pointing at a dispatched bundle." It says what `pf` publishes.
- `invocation.md:170` and `:172`: "`pf` accepts each as one argument." and "A link a bundle publishes names its target from the bundle's own folder, and `pf` resolves it from the working directory." Each says what `pf` accepts and resolves.

## Defects

None is open but the two held items above: `docs/writing/dispatch.md:26-37` and `invocation.md:235`.
