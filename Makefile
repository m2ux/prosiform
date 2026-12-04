# The repository's checks, one target each.
#
# Every target exits nonzero when its check fails, so the target that failed
# names the check that failed. `make check` runs the set and stops at the
# first failure. `make check-all` runs the same set whatever fails, then
# names each check that failed and exits nonzero when any did, so one run
# reports every failure. `CHECKS` lists the set both run. Continuous
# integration calls these same targets.
#
# The Python tools come from the build's locked development dependency group:
# `uv run --frozen` installs what `src/uv.lock` records and resolves
# nothing. The corpus, invocation, conformance, independence and releases checks
# reach the build under test through the corpus runner, and the conformance
# and independence checks read the corpus through the manifest reader beside
# it, which reads `jsonschema` from that same group, so the five run through
# it. The table, link, vocabulary and prose checks read documents through the
# shared reading, which finds code blocks with the build's own Markdown parser,
# so they run through it too. The smoke, layout and reachability checks depend
# on the standard library alone and run under `python3` directly.
#
# `make smoke` is the one check that does not run the build from this
# checkout: it builds the wheel, installs it into a throwaway environment and
# invokes the command by name from a directory of its own, which is how a
# caller reaches an installed entry point.
#
# `make conformance` reads the design, the corpus and the build under test:
# it reports which clause of the contract each fixture exercises, which
# clauses no fixture reaches, which declared code and exit status the corpus
# reaches, and whether the codes the build reports for itself are the codes
# the contract declares. `make independence` reads the same three and that
# report, and fails on a declaration or an entry naming an implementation:
# a term written the way a type, a function, a constant or a package is.
#
# `make corpus` runs the corpus against a build named by configuration:
# `PROSIFORM_BUILD` holds that build's command line, and the target fails
# without one, so a fixture is never reported as holding against a build that
# never ran. A fixture is one independent run, so the corpus runs a few at a
# time, as many as the host has cores unless `PROSIFORM_CORPUS_WORKERS` says
# otherwise, and reports in path order either way. `make invocation` reads the
# documented invocation against that
# same build's own help output, `make conformance` reads the codes it reports
# and `make independence` reads that report, and each fails without a build
# for the same reason.
#
# `make releases` reads the release tags naming HEAD and holds each build tag to
# the version that same build reports, and a contract tag beside it to the
# build tag's major and minor. A commit carrying no release tag passes
# without running the build, so the check constrains a release alone.
#
# `make triage` runs the corpus the same way and names each fixture the run
# fails under the drift category its run falls in, and each whose run failed
# in itself apart. It reports and writes nothing, so `make check` leaves it
# out. ARGS passes its options through: `--only CATEGORY` and the identities
# of the fixtures to triage.
#
# `make restate` runs the corpus the same way and writes the expected bundles,
# and the manifest's bundles entry, of each fixture triage files under a
# category restatement writes. It refuses and names every other fixture triage
# names, and then fails. It is a local authoring aid, so `make check` and
# continuous integration leave it out. ARGS passes its options through:
# `--write`, without which it names each fixture and writes nothing, and the
# identities of the fixtures to restate.
#
# `make harness` holds the checks' own tests: the manifest schema and its
# cases, the corpus runner's comparison, the catalogue, the conformance report
# and the documents the checks read. They need no configured build.
#
# `make eval-harness` holds the diagram-following eval's workflow corpus, its
# scorer, its runner and its report. Its tests bundle each workflow form with
# the `pf` the locked environment installs, score hand-made traces, run the
# runner against a stub agent, and report over hand-made session records, so
# they need no configured build and start no paid agent session. It is a
# manual target: `make check` never runs it, because it is the evaluation's
# own apparatus rather than the build's contract, and it costs minutes to
# prove what changes to the eval only.
#
# `make eval-diagrams` runs that eval against real agents, which costs money,
# so no other target depends on it and `make check` never starts it. It runs
# the default matrix within EVAL_BUDGET_TOKENS, which covers every session of
# that matrix at its default session cap; ARGS passes the runner's options
# through, a later `--budget-tokens` among them overriding the default. The
# harness is HARNESS, `claude`, `cursor` or `opencode`, and the CLI it names
# is what the run drives.
#
# `make render` draws the diagrams of the corpus's diagram-link fixtures with
# mermaid-cli, which `MERMAID_CLI` names, and fails without one. A Gantt
# fixture's diagram is clicked in a running page instead, with the browser
# mermaid-cli ships. mermaid-cli and the headless browser it drives are no
# dependency of the build, so `make check` leaves it out.
#
# Every target below is named by a command table in one of the repository's
# documents, which `make tables` holds true in both directions.

UV_RUN := uv run --project src --frozen
EVAL_BUDGET_TOKENS := 1047100000
HARNESS := opencode
TOOL_CONFIG := src/pyproject.toml
PYTHON_SOURCES := src/prosiform src/tests checks evals

.PHONY: check check-all test harness eval-harness corpus smoke lint format-check typecheck reachability lock-check layout tables links vocabulary prose invocation conformance independence releases triage restate render examples eval-diagrams

CHECKS := lock-check lint format-check typecheck reachability test harness corpus smoke layout tables links vocabulary prose invocation conformance independence releases

check: $(CHECKS)

check-all:
	@failed=; \
	for target in $(CHECKS); do \
		$(MAKE) --no-print-directory $$target || failed="$$failed $$target"; \
	done; \
	if [ -n "$$failed" ]; then echo "check-all: failed:$$failed"; exit 1; fi; \
	echo "check-all: every check passed"

test:
	cd src && uv run --frozen pytest

harness:
	$(UV_RUN) pytest --config-file $(TOOL_CONFIG) --rootdir . checks/tests

eval-harness:
	$(UV_RUN) pytest --config-file $(TOOL_CONFIG) --rootdir . evals/diagram-following

corpus:
	$(UV_RUN) python checks/corpus.py

triage:
	$(UV_RUN) python checks/triage.py $(ARGS)

restate:
	$(UV_RUN) python checks/restate.py $(ARGS)

smoke:
	python3 checks/smoke.py

lint:
	$(UV_RUN) ruff check --config $(TOOL_CONFIG) $(PYTHON_SOURCES)

format-check:
	$(UV_RUN) ruff format --check --config $(TOOL_CONFIG) $(PYTHON_SOURCES)

typecheck:
	$(UV_RUN) mypy --config-file $(TOOL_CONFIG) $(PYTHON_SOURCES)

reachability:
	python3 checks/reachability.py

lock-check:
	cd src && uv lock --check

layout:
	python3 checks/layout.py

tables:
	$(UV_RUN) python checks/tables.py

links:
	$(UV_RUN) python checks/links.py --online

vocabulary:
	$(UV_RUN) python checks/vocabulary.py

prose:
	$(UV_RUN) python checks/prose.py

invocation:
	$(UV_RUN) python checks/invocation.py

conformance:
	$(UV_RUN) python checks/conformance.py

independence:
	$(UV_RUN) python checks/independence.py

releases:
	$(UV_RUN) python checks/releases.py

render:
	python3 checks/render.py

examples:
	$(UV_RUN) python scripts/render-example.py --build 'uv run --project $(CURDIR)/src --frozen pf'

eval-diagrams:
	$(UV_RUN) python evals/diagram-following/run.py --harness $(HARNESS) --budget-tokens $(EVAL_BUDGET_TOKENS) $(ARGS)
