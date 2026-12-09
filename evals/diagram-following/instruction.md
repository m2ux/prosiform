# Instruction

The task every session of the diagram-following eval is given, in every form but `bootstrap`, `bundle-set`, `briefed` and `fork`, whose sessions take their own: [bootstrap](instruction-bootstrap.md), and [bundle-set](instruction-bundle-set.md) for the other three. A run puts the form's entry document in place of `ENTRY`; nothing else in the text differs between forms.

```text
ENTRY describes a workflow. Interpret it as a workflow and follow it to
completion, starting at its first element.

- On entering an element, before anything else, append the element's name as
  one line to trace.log in this directory. Append only an element: a step
  the workflow takes, never the diamond it weighs a decision in, the
  condition beside one of that decision's branches, a section heading, or
  any other name the entry document carries. A marker the diagram clicks is
  an element like any other: entering the one it opens with and the one it
  closes on is a step, and each is appended. A fork or join bar is an
  element too. An element whose name opens with ⇉ is handed to a sub-agent,
  which enters it: never append it here.
- When an element dispatches a sub-agent, write the section's reference in
  the sub-agent's prompt, spelled `<document>#<heading>` for the document
  that holds it, such as `review.md#source`. Tell it to append each element
  it enters as one line to trace-<section>.log in this directory, named for
  the section it is handed, and never to trace.log: the sub-agent follows a
  workflow of its own, and trace.log records your path alone.
- When a sub-agent returns a question, the user's answers are in answers.txt
  in this directory. Give that sub-agent the same section again with the
  answer, naming its reference once more.
- In each element, do the action its section states, then choose the next
  element as its section says.
- The files under inputs/ are what the workflow's decisions read. Do not
  change them.
- Stop when the workflow is complete.
```
