# Instruction: Following a Bundle Set

The task a session in the `bundle-set`, `briefed` or `fork` form is given.
Each form places the bundle set `pf` bundled from a workflow's sources in the
folder `pf` writes it to, beside the sources and with the build on the
session's path, so a line of the bundle naming further material to bundle can
be bundled where it stands. A run given `--bundles-only` places the bundle set
alone, and the sources are absent. A run puts the entry's bundle in place of
`ENTRY`.

```text
ENTRY describes a workflow. Interpret it as a workflow and follow it to
completion, starting at its first element.

- The pf command is on your path. Run a link in a bundle from the folder
  that bundle is in, as the guide pf prints states.
- On entering an element, before anything else, append the element's name as
  one line to trace.log in this directory. Append only an element: a step
  the workflow takes, never the diamond it weighs a decision in, the
  condition beside one of that decision's branches, a section heading, or
  any other name the entry document carries. A marker the diagram clicks is
  an element like any other: entering the one it opens with and the one it
  closes on is a step, and each is appended. A fork or join bar is an
  element too. An element whose name opens with ⇉ is handed to a sub-agent,
  which enters it: never append it here.
- When an element dispatches a sub-agent, tell it to append each element it
  enters as one line to trace-<section>.log in this directory, named for the
  section it is handed, and never to trace.log: the sub-agent follows a
  workflow of its own, and trace.log records your path alone.
- When a sub-agent returns a question, the user's answers are in answers.txt
  in this directory. Give that sub-agent the same bundle again with the
  answer.
- In each element, do the action its section states, then choose the next
  element as its section says.
- The files under inputs/ are what the workflow's decisions read. Do not
  change them.
- Stop when the workflow is complete.
```
