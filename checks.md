# Checks

Every check is a named `make` command. Continuous integration runs these same names, so a check cannot pass on a working copy and be missing remotely.

## Running the Checks

Two commands run every check in the sections below, from [Python](#python) to [Releases](#releases). `make check` answers whether the tree is sound, and `make check-all` what is wrong with it.

| Command | Runs |
| --- | --- |
| `make check` | Every check in the order the [`Makefile`](Makefile) lists them, stopping at the first failure. |
| `make check-all` | The same checks in the same order, each whether or not an earlier one failed, then names every check that failed. It exits nonzero when any failed. |

```bash
make check
make check-all
```

Three commands sit outside it, because each needs a tool or a budget the others do not; a fourth, `make eval-harness`, holds the diagram-following eval's own tests, which are dispatched by hand; and `make triage` reads a red corpus run and `make restate` writes from one, rather than checking anything. See [Outside `make check`](#outside-make-check).

## When Continuous Integration Runs

The [`Checks` workflow](.github/workflows/checks.yml) starts on three events.

- **Pull request.** One into `main`, or into an initiative or epic branch, runs `make check` when its change touches a path in the workflow's `CHECKED_PATHS`, the one place the path set is stated.
- **Push to `main`.** The merge commit is checked whatever it changed.
- **Manual dispatch.** Runs the checks and, unless the `eval-harness` input is cleared, `make eval-harness`. The eval harness is the evaluation's own apparatus, so it is dispatched by hand rather than run on every change.

A pull request that touches none of those paths is reported as not checked: the job passes without running `make check`, raises a notice titled `Checks did not run`, and states the same in its run summary. A reader of a merge record reads that notice as an unchecked change, not a passing one.

## What Each Check Asserts

### Python

| Command | Asserts |
| --- | --- |
| `make lock-check` | The lockfile matches the dependencies the project definition declares. |
| `make lint` | The repository's Python has no lint errors. |
| `make format-check` | That Python is formatted as the declared configuration formats it. |
| `make typecheck` | That Python type checks in strict mode. |
| `make reachability` | Every function and method the package defines is named by the package itself, or by a stated reason that reaches it from outside: a console script the project declares, a method Python calls by its name, or a framework hook listed in [`checks/reachability.py`](checks/reachability.py) with what calls it. A test naming a definition does not reach it. |
| `make test` | The Python build's test suite passes. A run that collects no test fails. |

### The Corpus

| Command | Asserts |
| --- | --- |
| `make harness` | The corpus and its runner are well formed. See [The harness](#the-harness). |
| `make corpus` | Every fixture in the corpus, run against the build under test, produces the result its manifest declares, and every fixture source declares its settings in a preset. Fixtures are independent runs of one process each, so they run a few at a time and the verdicts are reported in path order. |
| `make smoke` | The build installs into an environment, and its entry point bundles a declaring reference. |
| `make eval-harness` | The diagram-following eval's corpus, scorer, runner and report are well formed. Run by hand: `make check` never starts it. See [The eval harness](#the-eval-harness). |

#### The Harness

`make harness` checks the corpus and the tools around it, not the build.

- **Fixtures.** Every fixture matches the [manifest schema](fixtures/README.md).
- **Diagnostic codes.** Each catalogue of diagnostic codes is exactly the set the design declares.
- **Runner.** The runner decides a fixture's result from its manifest and files alone, and tells a run that failed in itself from one whose output moved.
- **Triage.** [Drift triage](#drift-triage) names each fixture under its own category, reports a selected category alone, and reports nothing for a passing corpus.
- **Restatement.** [Restatement](#restatement) writes nothing without `--write`, writes a stale fixture's bundles and its manifest's `bundles` entry with every other byte copied through, and refuses and names each fixture a reader decides.
- **Check targets.** `make check-all` runs every check of the set and names each that failed, and `make check` stops at the first.
- **Check readings.** Each check parses its own input correctly on cases written to be misread, and the heading-slug rule generates the anchors GitHub generated for a captured document.
- **Authoring guidance.** Each worked bundle command the [invocation guide](invocation.md) and the [README](README.md) show executes against a copy of its documented source directory. Manifest templates and focused activation/re-taking commands use the bundler's grammar; the architecture lists every package module.

#### The Eval Harness

`make eval-harness` checks the [diagram-following eval](evals/diagram-following/README.md), which is the evaluation's own apparatus rather than anything the build's contract states. It is a manual target: it proves what a change to the eval changed, and `make check` leaves it out so a build's checks do not wait on it.

- **Diagram-following corpus.** The [corpus](evals/diagram-following/workflow.py) bundles cleanly in every form, reporting only the warnings a workflow declares, and its forms differ only in their transitions. Each scenario's path is the walk through the diagram that its inputs determine, and the walk the bundle `pf` writes from the diagram form states.
- **Scorer.** The [scorer](evals/diagram-following/score.py) passes a run that walks that path with every action done. It classifies each failing run by how it departs from the path.
- **Eval runner.** The [runner](evals/diagram-following/run.py) is driven by a stub agent, and:
  - starts each session in a fresh workspace holding its form and inputs;
  - refuses a run, before its first session, when the config directory installs a plugin at a scope other than managed, enables one through unsigned remote settings, or declares a hook in its settings file, or when a form tree's or a workspace ancestor's `.claude` settings declare a hook, and records the managed configuration as counts and a fingerprint, naming none of it, its hooks counted from the hook events the transcripts show;
  - fails a run when a session carried context the runner did not supply;
  - records each session's transcript, usage, cost and verdict;
  - records a run whose every started session errored as refused, with the agent's own reason, whether or not its budget stopped it;
  - stops before the recorded tokens would pass the token budget.
- **Report.** The [report](evals/diagram-following/report.py) reads recorded results. It gives the pass rate and failure classes per model, form and scenario, and each one's difference from a baseline, the run's summed cost, and each failing session with the disposition its triage gave it. For a refused run it names the run's state and reason in place of a pass rate, and it writes a baseline only from a run that measured a cell.

#### Corpus and Smoke Details

- **Awaiting fixtures.** A fixture that declares work a later epic delivers is reported as awaiting it. One that already meets its manifest while awaiting fails.
- **No build, no pass.** `make corpus` fails when no build is configured. See [Choosing the build under test](#choosing-the-build-under-test).
- **Smoke location.** `make smoke` resolves the reference by name from a directory unrelated to this repository.

### Documentation

| Command | Asserts |
| --- | --- |
| `make layout` | Each of the four trees, `fixtures/`, `src/`, `docs/` and `evals/`, holds a tracked file. |
| `make tables` | The command and dependency tables in the documentation name every target the [`Makefile`](Makefile) declares and every dependency [`src/pyproject.toml`](src/README.md) declares, and nothing else. |
| `make links` | Every link in every document in this repository resolves, except those in the fixture corpus. |
| `make vocabulary` | The [glossary](docs/glossary.md) defines every contract term the design marks, and no page under `docs/` states a term it deliberately does not use. |
| `make prose` | No sentence of prose under `docs/` or in the [invocation guide](invocation.md) holds more than 40 words and no paragraph more than 120, each [glossary](docs/glossary.md) definition holds at most two sentences, every link to the contract design names the revision the [README](README.md) pins, and every page under `docs/` is reachable by links from the [documentation map](docs/README.md). |
| `make invocation` | The documented invocation names every argument, budget and exit status the build under test reports for itself, and nothing else, each reproducing that build's own help output, and it names the profile `-v` reports and carries the statements the contract requires of it. |

### The Contract

These two checks keep the corpus tied to the design rather than to any one build.

| Command | Asserts |
| --- | --- |
| `make conformance` | Every clause, code and exit status in the design is accounted for by fixtures, or recorded as out of their reach. See [Conformance](#conformance). |
| `make independence` | No fixture declaration and no line of the conformance report names an implementation. See [Independence](#independence). |

#### Conformance

`make conformance` reads the design, the corpus, and the codes the build under test reports for itself. Its coverage and its comparison therefore come from the contract and the build together, never from either alone.

- **Clauses.**
  - Each behavioural clause in the design lists the fixtures that exercise it.
  - A clause no fixture reaches is listed as uncovered.
  - A clause no source tree and invocation can express is recorded as unfixturable, with the reason and what states it instead.
  - A design section that states no behaviour is declared as such and carries no clause.
- **Codes and exit statuses.**
  - Each error code, warning code and exit status the contract declares is listed with the fixtures that reach it.
  - One that only an awaiting fixture declares is named unfixturable, with the work it awaits.
  - Each installation claim that no corpus run observes is listed as unfixturable, with the reason it is out of reach and the smoke-run property that would observe it.
- **Build agreement.** The codes the build under test reports are exactly the codes the contract declares.
- **Needs a build.** It fails when no build is configured.

#### Independence

`make independence` reads the same three inputs as conformance, plus the report between them. It keeps the corpus bound to the behaviour the design states, not to the build that happens to sit beside it.

- **The rule.** Any term written the way a type, function, field, constant, package or language is written must be one the contract names.
- **Where contract names come from.** The prose of the design's behavioural sections and its clause names, the terms the [glossary](docs/glossary.md) defines, and the interface the contract declares.
- **Build words.** A term a design section stating no behaviour marks in a code span is refused whatever its shape, unless the contract also names it or it names a file the fixture carries. The rest of that section's prose, bold included, is ordinary words.
- **Avoided terms.** A fixture description or identity stating a term the glossary deliberately does not use, in any segment of the identity's path, is refused, with the reason the glossary gives.
- **Needs a build.** It renders the conformance report, so it fails when no build is configured.

### Releases

| Command | Asserts |
| --- | --- |
| `make releases` | Each build tag naming HEAD names the version the build under test reports for `-v`, and a contract tag beside it shares its major and minor, as the [versioning policy](docs/maintaining/versioning.md) states. See [Release Tags](#release-tags). |

#### Release Tags

`make releases` reads the tags `git tag --points-at HEAD` lists, so it checks the commit under test and nothing else.

- **What it reads.** Tags under `python/` and `contract/`. A tag under another prefix names something other than a release and is passed over.
- **What fails it.** A `python/vX.Y.Z` tag on a build that reports another version, a `contract/vX.Y.Z` tag beside it naming another major or minor, and a release tag not spelled `vX.Y.Z`.
- **No tag, no build.** A commit carrying no release tag passes without running the build, and so does one carrying a contract tag alone. A build tag with no build configured fails.
- **Where it observes a release.** Release tags are made after the release merge, so the run that checks the merge sees none, and a tag push starts no workflow. The release procedure runs `make releases` locally once both tags name the merge and before they are pushed, as [Cutting a release](docs/maintaining/versioning.md#cutting-a-release) states. A manual dispatch of the `Checks` workflow on a release tag observes it in continuous integration: the checkout fetches every tag, since `fetch-depth: 0` fetches the whole history and its tags.

## Outside `make check`

| Command | Asserts |
| --- | --- |
| `make render` | Each diagram link form the corpus bundles renders under Mermaid as one followable link per link line. See [Rendering](#rendering). |
| `make eval-harness` | The diagram-following eval's corpus, scorer, runner and report are well formed. Dispatched by hand, because it proves what a change to the eval changed and not what the build does. See [The eval harness](#the-eval-harness). |
| `make examples` | Each case in [`scripts/examples.json`](scripts/examples.json) runs against the build, and its drawing under [`docs/images/`](docs/images/) shows the files the run read beside the bundles it wrote. |
| `make eval-diagrams` | Real agents follow the diagram-following workflows over the default matrix, and the report gives each cell's pass rate. See [The Diagram-Following Eval](#the-diagram-following-eval). |
| `make triage` | Nothing: it reports each fixture the corpus run fails under the drift category its run falls in, and writes no fixture. See [Drift Triage](#drift-triage). |
| `make restate` | Nothing: it writes the expected bundles of each fixture whose bundle text or names moved, refuses and names every other stale fixture, and fails on a refusal. Continuous integration never runs it. See [Restatement](#restatement). |

### Drift Triage

`make triage` runs the corpus as `make corpus` does and reads each fixture the run fails. A passing or awaited fixture is no drift, and a tree the corpus run passes produces no report.

- **Run failed in itself.** Named apart from every category, as `run failed in itself`: its output is no expectation.
- **Run reports something else.** `status` for another exit status, `streams` for other diagnostics or standard output.
- **Bundles laid out otherwise.** `layout` for another number of bundles than declared, or bundles outside one folder of the run's own; `names` for the declared number under another name.
- **Bundle content moved.** `inserted`, `removed`, `rewritten` one line for one in place, or `both`. A newline spelled another way is a line rewritten.
- **Selecting.** `ARGS="--only CATEGORY"` reports one category alone, and identities in `ARGS` limit the run to those fixtures.

```bash
make triage ARGS="--only rewritten"
```

### Restatement

`make restate` runs the corpus as `make triage` does and restates each fixture triage files under `names`, `inserted`, `removed`, `rewritten` or `both`: one whose run reports what its manifest declares and writes the declared number of bundles, spelled otherwise.

- **Dry by default.** Without `--write` it names each fixture it would restate and writes nothing.
- **What it writes.** The bundles under `expected/`, and the manifest's `bundles` entry where a name moved, edited in place so every other byte of the manifest is copied through. A bundle the run no longer writes is removed.
- **What it never writes.** `exit_status`, `diagnostics`, `stdout_contains`, `clauses`, `description` and `awaiting`: the fixture's contract.
- **What it refuses.** A run failed in itself, and a fixture under `status`, `streams` or `layout`. Each is named and left as it is, and any refusal makes the exit status nonzero.
- **Selecting.** Identities in `ARGS` limit the run to those fixtures.

```bash
make restate ARGS="--write"
```

### Rendering

- **What a link must open.** Each link opens the heading of the group its fixture's bundle rewrote it to. That is an anchor in the drawing or, for a Gantt task, the URL a click on it opens in a running page.
- **How it is drawn.** It draws each diagram-link fixture's expected bundle with [mermaid-cli](https://github.com/mermaid-js/mermaid-cli) 11.16.0, which drives a headless Chromium, and reads the anchors in the drawings.
- **Gantt diagrams.** A Gantt diagram binds its links as click handlers only when the page runs. So a Gantt fixture's bundle is loaded in a page, using the Mermaid and Chromium that mermaid-cli ships, and each clickable task is clicked to record the URL it opens.
- **Why it is outside.** Neither tool is a dependency of the build. The check fails when mermaid-cli is not configured.

### Example Drawings

`make examples` re-renders the pictures on the architecture pages. A case that stops producing its declared output is therefore drawn as it now behaves.

### The Diagram-Following Eval

`make eval-diagrams` runs the [diagram-following eval](evals/diagram-following/README.md), which states its budget, harness and options. It starts paid agent sessions, so no check depends on it. Instead, [the harness](#the-harness) holds its runner, scorer and report against a stub agent and recorded results.

## Setup

### Tool Environments

- **Pinned by the lockfile.** [`src/uv.lock`](src/README.md) pins the tools for `make lock-check`, `make lint`, `make format-check`, `make typecheck`, `make test`, `make harness`, `make eval-harness`, `make corpus`, `make triage`, `make restate`, `make examples` and `make eval-diagrams`.
- **Same environment.** `make invocation`, `make conformance` and `make independence` read the corpus through the same manifest reader and the build through the same runner, so they run from that environment too, and `make releases` reads the build through `make invocation`'s reading of it. `make tables`, `make links`, `make vocabulary` and `make prose` read documents through a reading that finds code blocks with the build's Markdown parser, so they run from it as well.
- **Standard library only.** `make smoke`, `make layout`, `make reachability` and `make render` are standard-library scripts in [`checks/`](checks/README.md), run under `python3` directly.

### Network Access

- `make smoke` builds and installs the wheel through `uv`, so it needs network access for the dependencies the wheel declares.
- `make links` reaches addresses outside this repository, so it needs network access and GitHub credentials.

### Choosing the Build Under Test

`make corpus`, `make triage`, `make restate`, `make invocation`, `make conformance`, `make independence` and `make releases` run whichever build configuration names. They never pick one themselves. So one corpus, one documented invocation and one declared surface bind every implementation of the contract.

`PROSIFORM_BUILD` holds that build's command line, split the way a shell splits one. A corpus run resolves it from the fixture's own directory.

```bash
export PROSIFORM_BUILD="uv run --project $PWD/src --frozen pf"
```

There is no default and no fallback. With nothing configured, the run fails rather than skipping the corpus, because a skipped corpus run inside a passing suite says nothing.

### Configuring mermaid-cli

`MERMAID_CLI` holds the mermaid-cli command line for `make render`, with no default. Its last word names `mmdc`, and the click program runs as `node` under the words before it.

```bash
export MERMAID_CLI="npx -p @mermaid-js/mermaid-cli@11.16.0 mmdc"
```
