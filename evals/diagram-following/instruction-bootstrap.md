# Instruction: Bundling a Skill

The task a session in the `bootstrap` form is given. That form places a skill
where the agent CLI discovers skills, and hands over the documents it names
without bundling them: the session finds the skill, bundles what it names,
and follows the bundle that comes out.

```text
A skill is available to you. Find it, do what it says, and follow the
workflow it leads you to to completion, starting at its first element.

- The skill names documents to bundle and how. Bundle them before reading
  any element's section: the bundle that run writes is the document that
  states the workflow.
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
- In each element, do the action its section states, then choose the next
  element as its section says.
- The files under inputs/ are what the workflow's decisions read. Do not
  change them.
- Stop when the workflow is complete.
```
