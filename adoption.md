# Adopting Prosiform

**Repository:** [m2ux/prosiform](https://github.com/m2ux/prosiform) (Apache-2.0) | **Companion Editor:** [m2ux/prosiform-studio](https://github.com/m2ux/prosiform-studio) | **Evaluated at:** `python/v0.47.0` (December 2026)

---

## 1. What Prosiform Actually Is (and Is Not)

Prosiform (`pf`) is a **deterministic, contract-specified compiler and empirical evaluation platform for modular, Markdown-based AI agent instruction libraries**.

It is **not** a generic prompt template engine, a runtime agent orchestrator, or a tool designed for casual human hand-authoring. Its intended operating model is **agent-authored, human-auditable instruction engineering**:

- **Agents author, refactor, and optimize** modular Markdown skill trees against `pf`'s strict compiler diagnostics (`-c -d json`) and empirical eval harness ([`evals/diagram-following/`](https://github.com/m2ux/prosiform/tree/main/evals/diagram-following)).
- **Prosiform compiles** those trees into minimal, self-contained, cryptographically verifiable worker bundles—routing stages to specific model capability tiers and binding environment/harness profiles once at the entry point.
- **Humans review and audit** readable Markdown, Mermaid workflow diagrams, and SHA-256 build ledgers (`ledger.yaml`) in Git or [Prosiform Studio](https://github.com/m2ux/prosiform-studio) rather than maintaining raw multi-file prompt sprawl.

If you evaluate Prosiform as a "Markdown bundler for humans to type by hand," it will look over-engineered. Evaluated as a **software-engineering compiler for agent-maintained instruction fleets**, its design makes immediate sense.

---

## 2. Genuine Strengths (Verified Against Source, Docs, and Evals)

### 2.1 Software-Engineering Architecture (SOLID & Ports-and-Adapters) for Agent Skills

Most agent skill libraries degrade into copy-pasted Markdown folders with duplicated rules, implicit cross-file assumptions, and harness-specific forks. Prosiform brings real software-engineering modularity to prose instructions via [`docs/writing/presets.md`](https://github.com/m2ux/prosiform/blob/main/docs/writing/presets.md), [`docs/writing/substitution.md`](https://github.com/m2ux/prosiform/blob/main/docs/writing/substitution.md), and [`example/project-lifecycle/README.md`](https://github.com/m2ux/prosiform/blob/main/example/project-lifecycle/README.md):

- **Dependency Inversion and Static Liskov Checks:** Workflow stages depend on abstract port sections rather than concrete implementations. An entry preset binds an adapter (for example, `ad-hoc` vs. `waterfall` SDLC, or `Claude` vs. `Codex` harness) via `subst` pairs. If an adapter omits a required section, compilation fails with `E_TARGET_NOT_FOUND` before an agent ever runs.
- **Layered Substitution Precedence:** Links resolve cleanly in deterministic order: **trial stubs** > **run-scoped configuration (`scope: run`)** > **writer-local pairs (`scope: document`)**, with section-exact keys checked before whole-document keys.
- **Reusable Policy Libraries (`use`):** Shared YAML preset files compose across documents with wildcard selectors, cycle detection (`E_IMPORT_CYCLE`), conflict detection, bounded `import-steps` budgets, and origin tracing via `pf --explain-preset` ([`invocation.md`](https://github.com/m2ux/prosiform/blob/main/invocation.md)).

### 2.2 Abstract Capability-Level Model Routing

Multi-agent workflows rarely need frontier models for every step. [`docs/writing/models.md`](https://github.com/m2ux/prosiform/blob/main/docs/writing/models.md) decouples what a stage needs from which model runs it:

- Each stage declares an abstract capability tier (`level: retrieval`, `level: judgement`), never a hardcoded vendor model string.
- The run's entry maps capability levels to concrete models (`levels: { retrieval: haiku, judgement: opus }`), and named presets (such as `trial`) override mappings for cost/quality sweeps across the entire dispatch tree.
- `pf` publishes the resolved model (`on haiku`, `on opus`) on every dispatch link, pick line, lifted brief, and Mermaid diagram comment, refuses unmapped tiers (`E_LEVEL_UNMAPPED`), and records every resolved mapping in `ledger.yaml`.

### 2.3 Typed Choice Groups, Brief Lifting, and Explicit Operator Semantics

Prosiform replaces ambiguous prose delegation with explicit, statically checked link semantics ([`docs/writing/operators.md`](https://github.com/m2ux/prosiform/blob/main/docs/writing/operators.md), [`docs/writing/choices.md`](https://github.com/m2ux/prosiform/blob/main/docs/writing/choices.md), [`docs/writing/briefs.md`](https://github.com/m2ux/prosiform/blob/main/docs/writing/briefs.md)):

- **Distinct link operators:** `¬` (deferral to a later run), `→` (same-agent split bundle), `⇉` (sub-agent dispatch), and `↳` (section composition), plus `¬↳` (deferred composition). Parallel work is represented cleanly as Mermaid fork/join structures rather than ad-hoc syntax.
- **Caller/callee separation (`brief`):** A dispatched stage can declare a `brief` section that `pf` lifts into the caller's bundle around the dispatch link, keeping caller setup instructions out of the callee's hot path while preserving both in one source file.
- **Mutually exclusive choice groups:** Orthogonal choices (such as `Harness` and `Profile`) enforce exact cardinality (`E_ALTERNATIVE_UNRESOLVED`), support interactive/agentic prompting (exit code `5`, `I_CHOICE_REQUIRED`, answered via `--pick`), and compile picking dispatches into one pre-built bundle per alternative.

### 2.4 First-Class Mermaid Diagram Link Compilation

Workflows drawn in Mermaid are treated as executable link graphs rather than passive illustrations ([`docs/writing/diagram-links.md`](https://github.com/m2ux/prosiform/blob/main/docs/writing/diagram-links.md)):

- `pf` follows and rewrites local links inside `mermaid` blocks across **flowcharts** (`click`), **class diagrams** (`link`), **sequence diagrams** (`link` / `links`, including `#35;` fragment encoding), and **Gantt charts** (`click <task> href`).
- Operator marks (`⇉`, `→`, `¬`, `↳`) are read from node/class labels, preset tags and `?` pick tokens are read from tooltips, and dispatched nodes receive `%% <node> on <model>` comments automatically.
- Paired with [Prosiform Studio](https://github.com/m2ux/prosiform-studio), humans can click through Mermaid diagram links and code-span links that standard Markdown renderers leave inert ([`README.md`](https://github.com/m2ux/prosiform/blob/main/README.md)).

### 2.5 Stage-Level Mocking, Substitution, and Cryptographic Build Provenance

- **Non-destructive mocking (`stub`) and layered substitution:** An entry `stub` preset can redirect any link anywhere down a multi-agent dispatch tree (for example, swapping `review.md` to `recorded-review.md` two dispatches deep) without editing production skill files ([`docs/writing/substitution.md`](https://github.com/m2ux/prosiform/blob/main/docs/writing/substitution.md)). Lookup follows a strict hierarchy (**trial stubs** > **run-scoped configuration** > **writer-local pairs**, exact section before whole document). Off-entry stub hijacking is refused (`E_STUB_OFF_ENTRY`), active stubs always emit `W_SUBST_USED` so test stand-ins cannot silently ship, and stale pairs warn (`W_SUBST_UNUSED`).
- **Self-bootstrapping agent guide:** Every compiled bundle opens with `# § Instructions` instructing the agent to run bare `pf` for the build's canonical operator guide—keeping protocol boilerplate out of every bundle while ensuring the agent always reads the version-matched rules ([`docs/running/bundles.md`](https://github.com/m2ux/prosiform/blob/main/docs/running/bundles.md)).
- **Invariant-checked candidate reparsing and atomic publication:** Before publishing a single byte, `pf` reparses every candidate bundle against its provenance record to verify its **formal invariants**—including byte-level prose/code preservation, no accidental new links from literal brackets, exact region coverage, H6 depth bounds, and Markdown container boundary safety (`E_UNSAFE_BUNDLE_BOUNDARY`, preventing one section from being silently swallowed into a preceding list or block). It then re-hashes every source to catch mid-run edits and swaps the run folder atomically so a failed run publishes nothing ([`docs/internals/validation.md`](https://github.com/m2ux/prosiform/blob/main/docs/internals/validation.md), [`docs/running/bundles.md`](https://github.com/m2ux/prosiform/blob/main/docs/running/bundles.md)).
- **Verifiable build ledgers (`--ledger` and `--verify`):** [`docs/running/ledger.md`](https://github.com/m2ux/prosiform/blob/main/docs/running/ledger.md) emits `ledger.yaml` and `ledger.yaml.sha256` atomically alongside bundles, recording every opened source hash, resolved preset/import origin, substitution pair, dispatch, capability level, and output bundle hash. `pf --verify FOLDER` independently validates that neither sources nor published bundles have drifted.
- **Filesystem confinement and resource budgets:** Source access uses rooted, no-follow POSIX directory walks (`O_NOFOLLOW`, `O_DIRECTORY`, `O_CLOEXEC`) with symlink refusal and explicit failure budgets (`files`, `file-bytes`, `input-bytes`, `output-bytes`, `targets`, `links`, `import-steps`, `nesting`, `depth`) that fail cleanly instead of silently truncating instructions.

### 2.6 Unusually Rigorous Verification and Empirical Evaluation

Most open-source agent tooling relies on anecdotal demos. Prosiform ships two verification systems that are rare in this category:

1. **Implementation-independent conformance oracle:** A fixture corpus sorted by category, driven against any binary configured via `PROSIFORM_BUILD`, plus repository checks ([`checks/README.md`](https://github.com/m2ux/prosiform/blob/main/checks/README.md)) enforcing doc-to-CLI parity (`invocation.py`), vocabulary consistency (`vocabulary.py`), dead-code elimination (`reachability.py`), headless Mermaid click verification (`render.py`), and spec independence (`independence.py`).
2. **Multi-harness empirical eval suite:** [`evals/diagram-following/`](https://github.com/m2ux/prosiform/tree/main/evals/diagram-following) tests compiled vs. uncompiled workflows across `claude`, `opencode`, `codex`, and `cursor` with scrubbed environments, SHA-256 managed-config fingerprinting, and USD/token guards. Recorded results in [`evals/diagram-following/report.md`](https://github.com/m2ux/prosiform/blob/main/evals/diagram-following/report.md) and [`evals/diagram-following/README.md`](https://github.com/m2ux/prosiform/blob/main/evals/diagram-following/README.md) show:
   - **Multi-agent dispatch lift on cheap models:** On `openrouter/deepseek/deepseek-v4.1-flash-1017`, prose-only `authored` dispatch scored **0% (0/15, 15 `undispatched`)**, whereas `bundle-set` jumped to **73% (11/15)**. On `claude-haiku-5-5` (`--bundles-only`), Mermaid `fork` dispatches reached **87% (13/15)** in `fork-dispatch` and **96% (24/25)** in `hand-over`.
   - **Token and cost reduction:** Across 120 sessions each on `deepseek-v4.1-flash-1017`, `bundle` used **23% fewer mean tokens** (223,946 vs. 291,774) and **18% lower cost** ($0.006086 vs. $0.007443) than raw `tree`.

---

## 3. Intentional Layer Boundaries vs. Genuine Weaknesses

Prospective users should distinguish between **what Prosiform deliberately refuses to own** (clean separation of concerns) and **actual limitations or unproven gaps** in the current release.

### 3.1 Intentional Boundary: Compile-Time Layer Only (No Runtime Enforcement)

Prosiform intentionally stops at compilation, provenance (`ledger.yaml`), and offline evaluation. Runtime enforcement—sandboxing filesystems, enforcing `on <model>` routing, and blocking unauthorized tool calls—deliberately belongs to the execution harness or gateway layer, not the instruction compiler. [`docs/running/ledger.md`](https://github.com/m2ux/prosiform/blob/main/docs/running/ledger.md) states this boundary explicitly under *Outside the ledger*.

Prospective users still need to plan for that boundary operationally, because Prosiform's own eval data shows what happens when cheap models run without external harness isolation:

- On `deepseek-v4.1-flash-1017`, `agent-pick` scored **0% (0/20)**—15 sessions bypassed the bundle contract to open raw source files (`read_source`), and 4 executed unstated `pf` calls (`unstated_run`).
- `dispatch-brief` scored **20% (`bundle-set`, 2/10)** and **30% (`briefed`, 3/10)** due to the same `read_source` and `unstated_run` violations.

**What this means for adoption:** Do not expect `pf` to act as a security or execution boundary. Pair Prosiform's compiled bundles and `ledger.yaml` with a harness or gateway that enforces workspace isolation (such as exposing only compiled bundles), model routing, and tool permissions.

### 3.2 Weakness: Minimal Reliability Delta on Simple Single-Agent Workflows

If your use case is a single agent reading a modest folder of Markdown instructions, Prosiform's reliability benefit is currently small:

- On `deepseek-v4.1-flash-1017`, unbundled `tree` (120/120), `prose` (45/45), and `linked` (45/45) all already scored **100%** ([`report.md`](https://github.com/m2ux/prosiform/blob/main/evals/diagram-following/report.md)).
- On `claude-haiku-5-5` (`mvp-proof`), `tree` scored **97.3% (73/75)** versus `bundle` at **100% (75/75)**.

For simple single-agent reading, bundling buys roughly **20% token/cost savings**, not a dramatic pass-rate unlock. Prosiform's real payoff appears in **multi-agent dispatch, cross-harness/profile reuse, and capability-tier model routing**.

### 3.3 Gap: The Agent-Authoring and Real-World Optimization Loop Is Still Work in Progress

Prosiform's strategic thesis is an agent-driven platform that designs and optimizes instruction libraries. Prospective users should know which halves of that loop are proven today and which remain open on the roadmap:

- **Proven today:** Deterministic compilation (`v0.47.0`, held by the fixture corpus) and empirical evaluation of *bundle-reading* on synthetic workflow shapes (`evals/diagram-following/`).
- **Still open / unproven:**
  - Autonomous agent authoring of Prosiform source trees is still an open proposal ([#208 `[P04] Markdown Authoring`](https://github.com/m2ux/prosiform/issues/208)).
  - End-to-end real-world benchmarking of a complex production skill compiled vs. plain is still an open initiative ([#734 `[I16] Real-Use Eval`](https://github.com/m2ux/prosiform/issues/734) and [#771 `[I16:E03] Field Scale: Work Planner`](https://github.com/m2ux/prosiform/issues/771)).

Until `#208` and `[I16]` close with published numbers, the full "autonomous self-optimizing instruction platform" is a well-architected foundation rather than a turnkey loop.

### 3.4 Trade-Off: High Specification Weight (Unsuitable for Manual Authoring)

[`docs/design.md`](https://github.com/m2ux/prosiform/blob/main/docs/design.md) is a long, dense specification. Between Unicode operator marks (`¬`, `→`, `⇉`, `↳`, `¬↳`), layered substitution precedence, layout `group` vs. `choice` groups, `?group` pick tokens, and brief-lifting rules, **hand-authoring Prosiform sources in a plain text editor has a steep learning curve**. Plan to use agent-assisted authoring and/or [Prosiform Studio](https://github.com/m2ux/prosiform-studio) rather than expecting general engineering teams to write the grammar manually.

### 3.5 Practical Constraints: Platform, Runtime, and Maturity

- **POSIX-only and Python 3.13+:** Working-directory confinement depends on `O_NOFOLLOW`, `O_DIRECTORY`, and `O_CLOEXEC` (Linux and macOS; native Windows is unsupported, per [`invocation.md`](https://github.com/m2ux/prosiform/blob/main/invocation.md)). Distribution currently requires Python 3.13+ (published as wheel and Debian `.deb` packages on [GitHub Releases](https://github.com/m2ux/prosiform/releases)).
- **Strict Markdown profile (no raw HTML):** Sources must conform to `prosiform-markdown` (CommonMark-based); raw HTML in source documents is refused ([`README.md`](https://github.com/m2ux/prosiform/blob/main/README.md)).
- **Shell access required for dynamic flows:** Agents following compiled bundles run bare `pf` for the guide and invoke `pf` again for deferrals (`¬`) or `--pick` choices, so the execution harness needs `pf` on `PATH` unless all bundles are pre-compiled externally.
- **Pre-1.0 Python implementation:** The current release (`python/v0.47.0`) is actively shipping rapid changes (including hot-fixes [#1019](https://github.com/m2ux/prosiform/issues/1019)–[#1022](https://github.com/m2ux/prosiform/issues/1022)). A planned Rust production build ([#532 `[I13]`](https://github.com/m2ux/prosiform/issues/532)) has not yet been implemented.
- **Requires a capable execution harness:** Because runtime enforcement intentionally sits outside Prosiform, your execution layer (`claude`, `codex`, `opencode`, `cursor`, or a custom runner/gateway) must honor `on <model>` routing and isolate worker workspaces.

---

## 4. Summary Decision Matrix: Should You Adopt Prosiform Today?

| Your Situation | Fit | Honest Reasoning |
| --- | --- | --- |
| Running multi-agent skill libraries across multiple harnesses (`Claude`, `Codex`, `Cursor`, `OpenCode`) or profiles (`prod` vs. `fixture`) | **Strong fit** | `scope: run`, Ports & Adapters `subst`, and choice groups directly eliminate copy-paste skill drift. |
| Pushing high-volume worker stages onto cheap models (`haiku`, `deepseek-flash`) with empirical cost/reliability verification | **Strong fit** | `level`/`levels` routing, `brief` lifting, `bundle-set` dispatch, and `evals/diagram-following/` are built specifically for this. |
| Needing auditable, reproducible instruction builds in regulated or enterprise workflows | **Strong fit (with an appropriate runtime)** | `--ledger`, `--verify`, invariant-checked candidate validation, and atomic publication deliver rigorous compile-time reproducibility and auditability, provided Prosiform is paired with a runtime or gateway that enforces execution-time model and tool policy. |
| Small team maintaining a few single-agent `SKILL.md` files by hand | **Poor fit** | Unbundled Markdown trees already score 97–100% on single-agent tasks; the grammar weight is not justified. |
| Expecting a turnkey runtime that guarantees cheap agents cannot read forbidden files or invoke unauthorized tools | **Poor fit** | Prosiform is a compile-time tool; runtime sandboxing and policy enforcement must come from your execution harness or gateway. |

---

## 5. Recommended Adoption Path

1. **Start with inspection, not migration:** Run `pf -c --ledger` on [`example/project-lifecycle`](https://github.com/m2ux/prosiform/tree/main/example/project-lifecycle) and [`example/local-choice-groups`](https://github.com/m2ux/prosiform/tree/main/example/local-choice-groups) to see Ports-and-Adapters compilation and `ledger.yaml` output firsthand.
2. **Adopt for multi-agent dispatch first:** Target workflows where a coordinator dispatches specialized sub-agents across different model tiers—that is where Prosiform's empirical lift (`0% -> 73–96%`) and token savings (`~23%`) actually pay off.
3. **Isolate worker sandboxes:** Publish bundles into a dedicated run folder (`-o`), expose only the compiled bundles to cheap workers, and verify `ledger.yaml` in CI with `pf --verify`.
4. **Watch two milestones before standardizing org-wide:** Closure of [#208 (agent authoring)](https://github.com/m2ux/prosiform/issues/208) and [#771 (real-world Work Planner benchmark)](https://github.com/m2ux/prosiform/issues/771).
