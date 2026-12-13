# Agent Instructions

How an agent writes in this repository.

## Docstrings and comments

This section holds for all code in the repository. A rule the code implements is stated once, in the docstring of the narrowest unit that implements it: the function or class whose code applies it, and the module only where no narrower unit does. Where several units apply one rule, one of them owns it and the others name it. Every other docstring states what its own unit does and names the rules it relies on by their owner.

- **Module docstring.** The module's responsibility and the contract it offers its callers.
- **Class or function docstring.** What that unit does, what it takes and what it returns, and any invariant a caller must keep. A class that only holds values states what each holds; a rule about a value is owned by the code that applies it.
- **A rule another unit owns.** Named by its owner and the rule, as the frontmatter delimiters `source.frontmatter` states, and never restated or paraphrased.
- **Comment.** Why the code is as it is, where the code cannot say it. A comment never states what the code does or how it came to be.

A change to a rule edits its owner's docstring and the code that implements it, and no other docstring or comment.

## Tests

A behaviour's test belongs to one layer.

- **Fixture.** A behaviour a source tree and an invocation can state is held by a fixture in the corpus under `fixtures/`.
- **Build test.** A test under `src/tests/` holds what no fixture reaches: a result returned in process, the human diagnostic format, and a field no manifest declares.

## Documentation

This section holds for every page under `docs/` and for `invocation.md`. The first reader is a skill author. The [documentation map](docs/README.md) orders pages by topic. A page uses only terms its own topic or an earlier one introduces, or links the term's glossary section.

### Page template

Each page under `docs/writing/` and `docs/running/` carries these parts in this order. A reference card carries the parts it has content for.

1. **Title and subtitle.** The contract term, which is also the file name, then one plain line.
2. **Why.** At most three sentences on the problem the feature answers.
3. **Example.** A real-run panel from `docs/images/`, or a before-and-after block from a fixture the page cites.
4. **The basics.** The rules a first use needs, as bullets with bold leads.
5. **Diagram.** Where the page holds a decision or a flow.
6. **In depth.** One H3 for each edge topic.
7. **What is refused.** A table of the situation, its code and what to change.
8. **Contract.** The design rules the page summarises, and the fixtures holding a build to them.
9. **Next.** One link to the next page of the reading path.

### Writing limits

`make prose` holds these, and `checks/prose.py` states how each is counted. The contract design, `docs/design.md`, is exempt from the sentence and paragraph limits and from the glossary's avoided terms.

- **Sentence.** A sentence of prose holds at most 40 words.
- **Paragraph.** A paragraph of prose, a list item among them, holds at most 120 words.
- **Glossary definition.** A definition holds at most two sentences, beside a link to the page that states the term's rules.
- **Reachability.** Every page under `docs/` is reachable by links from `docs/README.md`.

### Writing rules

Review holds these.

- **Terms.** One new term to a paragraph. A term is bold at its first use on a page and links its glossary section there. Bold marks nothing else but a list item's lead.
- **Order.** The rule a first use needs precedes its exceptions, and an example precedes the rules it shows.
- **Codes.** A diagnostic code stands in the page's refusal table, never in a paragraph. `docs/running/diagnostics.md` states what each code means and its exit status.
- **Overloaded words.** Each is qualified: layout group and choice group, heading level and capability level, composition scope and substitution scope, bundle set and set, grouping depth, expansion depth and dispatch depth.
- **Present tense.** A page states the system as it is, with no history and no staging.
- **Counts.** A page states no tally of a set the contract or the repository holds: its marks, fields, options, modes or fixtures. It names the set, and the list or table beside it shows its size. A quantity a rule defines is stated by the page owning the rule, and an example's narration may size the example it shows.
- **Examples.** A command, an output or a bundle shown on a page comes from a run of the build or from a fixture the page cites. `scripts/render-example.py` generates the panels under `docs/images/`.
- **Figures.** One idea to a figure, in at most nine nodes with labels in plain words. A flowchart runs left to right for a flow and top down for a tree or a decision, and a sequence diagram shows actors taking turns. The caption states the takeaway, and the figure follows the sentence it illustrates.

### Owner rule

A rule is stated on one page, its owner. Every other page names the rule in one sentence and links the owner. A glossary entry defines its term and links the owner. A page's refusal table owns each situation the page refuses.

The guide `pf` prints with no arguments is the build's own text, written for the agent following a bundle. No page restates a rule of it.

A change to a rule edits its owning page, and no other page.
